from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.predictive import (
    PredictiveAnalyzeRequest,
    PredictiveAnalyzeResponse,
    RelatedMatterOut,
    RelatedResearchOut,
)
from app.services import predictive
from app.services.audit import write_audit

router = APIRouter(prefix="/api/predictive", tags=["predictive"])


@router.post("/analyze", response_model=PredictiveAnalyzeResponse)
async def analyze(
    body: PredictiveAnalyzeRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not body.description or not body.description.strip():
        raise HTTPException(status_code=422, detail="Description must not be empty")

    try:
        result = await predictive.analyze(
            db,
            predictive.CurrentUser(id=user.id, firm_id=user.firm_id, role=user.role),
            body.description,
        )
    except RuntimeError as exc:
        # Mirrors /api/search: LLM provider misconfigured is a 503, not a 500.
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="predictive_analyze",
        entity_type="predictive", metadata={"had_insight": result.had_insight},
    )
    await db.commit()

    return PredictiveAnalyzeResponse(
        description=result.description,
        had_insight=result.had_insight,
        brief=result.brief,
        related_matters=[RelatedMatterOut(**vars(m)) for m in result.related_matters],
        related_research=[RelatedResearchOut(**vars(r)) for r in result.related_research],
    )
