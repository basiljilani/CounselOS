from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_role
from app.core.security import hash_password
from app.database import get_db
from app.models import AuditLog, User
from app.schemas.audit import AuditLogOut
from app.schemas.user import UserCreate, UserOut
from app.services.audit import write_audit


class UserStatusRequest(BaseModel):
    is_active: bool

router = APIRouter(prefix="/api", tags=["admin"])


@router.get("/users", response_model=list[UserOut])
async def list_users(
    admin: User = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(User.firm_id == admin.firm_id).order_by(User.created_at)
    )
    return list(result.scalars().all())


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
    body: UserCreate,
    admin: User = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(
        firm_id=admin.firm_id,
        email=body.email,
        full_name=body.full_name,
        password_hash=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    await db.flush()
    await write_audit(
        db, firm_id=admin.firm_id, user_id=admin.id, action="create_user",
        entity_type="user", entity_id=user.id, metadata={"role": body.role},
    )
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/users/{user_id}/status", response_model=UserOut)
async def set_user_status(
    user_id: uuid.UUID,
    body: UserStatusRequest,
    admin: User = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate (offboard) or reactivate a user. Deactivating blocks login and
    flags their still-searchable documents in the knowledge-retention view."""
    target = await db.get(User, user_id)
    if target is None or target.firm_id != admin.firm_id:
        raise HTTPException(status_code=404, detail="User not found")
    if target.id == admin.id and not body.is_active:
        raise HTTPException(status_code=400, detail="You cannot deactivate yourself")
    target.is_active = body.is_active
    await write_audit(
        db, firm_id=admin.firm_id, user_id=admin.id,
        action="activate_user" if body.is_active else "deactivate_user",
        entity_type="user", entity_id=target.id,
    )
    await db.commit()
    await db.refresh(target)
    return target


@router.get("/audit", response_model=list[AuditLogOut])
async def list_audit(
    action: str | None = Query(None),
    entity_type: str | None = Query(None),
    user_id: uuid.UUID | None = Query(None),
    since: datetime | None = Query(None),
    until: datetime | None = Query(None),
    q: str | None = Query(None, description="Free-text match on action/entity_type"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    caller: User = Depends(require_role("partner", "admin")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AuditLog).where(AuditLog.firm_id == caller.firm_id)
    if action:
        stmt = stmt.where(AuditLog.action == action)
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)
    if user_id:
        stmt = stmt.where(AuditLog.user_id == user_id)
    if since:
        stmt = stmt.where(AuditLog.created_at >= since)
    if until:
        stmt = stmt.where(AuditLog.created_at <= until)
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(
            func.lower(AuditLog.action).like(like)
            | func.lower(AuditLog.entity_type).like(like)
        )
    stmt = stmt.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/audit/actions", response_model=list[str])
async def list_audit_actions(
    caller: User = Depends(require_role("partner", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Distinct action values seen for this firm — powers the Logs filter dropdown."""
    result = await db.execute(
        select(AuditLog.action)
        .where(AuditLog.firm_id == caller.firm_id)
        .distinct()
        .order_by(AuditLog.action)
    )
    return [row[0] for row in result.all()]
