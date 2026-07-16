from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import assert_can_access, get_current_user, require_role
from app.core import access
from app.database import get_db
from app.models import Matter, MatterAccess, User
from app.schemas.matter import (
    GrantAccessRequest,
    MatterCreate,
    MatterOut,
)
from app.services.audit import write_audit

router = APIRouter(prefix="/api/matters", tags=["matters"])


@router.get("", response_model=list[MatterOut])
async def list_matters(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Only matters the caller can access (ethical wall applied in SQL)."""
    ids = await access.accessible_matter_ids(
        db, firm_id=user.firm_id, user_id=user.id, role=user.role
    )
    if not ids:
        return []
    result = await db.execute(
        select(Matter).where(Matter.id.in_(ids)).order_by(Matter.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("", response_model=MatterOut, status_code=status.HTTP_201_CREATED)
async def create_matter(
    body: MatterCreate,
    user: User = Depends(require_role("partner", "admin")),
    db: AsyncSession = Depends(get_db),
):
    matter = Matter(firm_id=user.firm_id, created_by=user.id, **body.model_dump())
    db.add(matter)
    await db.flush()
    # Creator gets an explicit grant so restricted matters remain accessible to them.
    db.add(MatterAccess(matter_id=matter.id, user_id=user.id, granted_by=user.id))
    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="create_matter",
        entity_type="matter", entity_id=matter.id,
    )
    await db.commit()
    await db.refresh(matter)
    return matter


@router.get("/{matter_id}", response_model=MatterOut)
async def get_matter(
    matter_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await assert_can_access(db, user, matter_id)
    matter = await db.get(Matter, matter_id)
    if matter is None:
        raise HTTPException(status_code=404, detail="Matter not found")
    return matter


@router.post("/{matter_id}/access", status_code=status.HTTP_204_NO_CONTENT)
async def grant_access(
    matter_id: uuid.UUID,
    body: GrantAccessRequest,
    user: User = Depends(require_role("partner", "admin")),
    db: AsyncSession = Depends(get_db),
):
    matter = await db.get(Matter, matter_id)
    if matter is None or matter.firm_id != user.firm_id:
        raise HTTPException(status_code=404, detail="Matter not found")
    target = await db.get(User, body.user_id)
    if target is None or target.firm_id != user.firm_id:
        raise HTTPException(status_code=404, detail="User not found")
    existing = await db.get(MatterAccess, {"matter_id": matter_id, "user_id": body.user_id})
    if existing is None:
        db.add(
            MatterAccess(
                matter_id=matter_id, user_id=body.user_id, granted_by=user.id
            )
        )
    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="grant_access",
        entity_type="matter", entity_id=matter_id,
        metadata={"granted_to": str(body.user_id)},
    )
    await db.commit()


@router.delete(
    "/{matter_id}/access/{target_user_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def revoke_access(
    matter_id: uuid.UUID,
    target_user_id: uuid.UUID,
    user: User = Depends(require_role("partner", "admin")),
    db: AsyncSession = Depends(get_db),
):
    matter = await db.get(Matter, matter_id)
    if matter is None or matter.firm_id != user.firm_id:
        raise HTTPException(status_code=404, detail="Matter not found")
    existing = await db.get(
        MatterAccess, {"matter_id": matter_id, "user_id": target_user_id}
    )
    if existing is not None:
        await db.delete(existing)
    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="revoke_access",
        entity_type="matter", entity_id=matter_id,
        metadata={"revoked_from": str(target_user_id)},
    )
    await db.commit()
