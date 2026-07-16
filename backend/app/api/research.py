"""Research library endpoints. Available to every authenticated role — this is
public legal knowledge, not client work product, so there is no ethical wall
to apply here (unlike /api/search and /api/matters)."""
from __future__ import annotations

import asyncio
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.research import ResearchItemOut, ResearchSearchResult, ResearchTopicCount
from app.services import research as research_service
from app.services.embeddings import get_embedder

router = APIRouter(prefix="/api/research", tags=["research"])


@router.get("", response_model=list[ResearchItemOut])
async def list_research(
    topic: str | None = Query(None),
    item_type: str | None = Query(None),
    q: str | None = Query(None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await research_service.list_research(db, topic=topic, item_type=item_type, q=q)


@router.get("/topics", response_model=list[ResearchTopicCount])
async def topic_counts(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import func, select

    from app.models import ResearchItem

    result = await db.execute(
        select(ResearchItem.topic, func.count()).group_by(ResearchItem.topic)
    )
    return [ResearchTopicCount(topic=t, count=c) for t, c in result.all()]


@router.get("/search", response_model=list[ResearchSearchResult])
async def semantic_search(
    q: str = Query(..., min_length=1),
    topic: str | None = Query(None),
    k: int = Query(8, ge=1, le=20),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    embedder = get_embedder()
    qvec = await asyncio.to_thread(embedder.embed_query, q)
    rows = await research_service.vector_search_research(db, qvec, k=k, topic=topic)
    return [ResearchSearchResult(**row) for row in rows]


@router.get("/{item_id}", response_model=ResearchItemOut)
async def get_item(
    item_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    item = await research_service.get_research_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Research item not found")
    return item
