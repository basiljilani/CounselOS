from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.search import Citation, SearchRequest, SearchResponse
from app.services import retrieval

router = APIRouter(prefix="/api", tags=["search"])


@router.post("/search", response_model=SearchResponse)
async def search(
    body: SearchRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not body.query or not body.query.strip():
        raise HTTPException(status_code=422, detail="Query must not be empty")

    try:
        result = await retrieval.search(
            db,
            retrieval.CurrentUser(id=user.id, firm_id=user.firm_id, role=user.role),
            body.query,
        )
    except RuntimeError as exc:
        # Raised by services.llm.get_llm() when the configured provider has no
        # credentials (e.g. ANTHROPIC_API_KEY unset). Retrieval itself already
        # succeeded — this is a config gap, not a search failure.
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return SearchResponse(
        query=result.query,
        had_answer=result.had_answer,
        answer=result.answer,
        citations=[
            Citation(
                marker=c.marker,
                document_id=c.document_id,
                filename=c.filename,
                page_start=c.page_start,
                page_end=c.page_end,
                snippet=c.snippet,
                score=c.score,
            )
            for c in result.citations
        ],
    )
