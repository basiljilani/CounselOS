"""Research library service: list/filter/keyword search + semantic vector
search over research_items. Not wall-filtered — this is public legal
knowledge (case law, legislation), never client work product.
"""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.access import format_vector
from app.models import ResearchItem

RESEARCH_VECTOR_SEARCH_SQL = """
SELECT id, title, citation, item_type, court, jurisdiction, decided_date,
       source_name, source_url, topic, summary, tags, created_at,
       1 - (embedding <=> (:query_vec)::vector) AS score
FROM research_items
{topic_filter}
ORDER BY embedding <=> (:query_vec)::vector
LIMIT :k;
"""


async def vector_search_research(
    db: AsyncSession,
    query_vec: list[float],
    *,
    k: int = 6,
    topic: str | None = None,
) -> list[dict]:
    from sqlalchemy import text

    params: dict = {"query_vec": format_vector(query_vec), "k": k}
    topic_filter = ""
    if topic:
        topic_filter = "WHERE topic = :topic"
        params["topic"] = topic
    sql = text(RESEARCH_VECTOR_SEARCH_SQL.format(topic_filter=topic_filter))
    result = await db.execute(sql, params)
    return [dict(row._mapping) for row in result.all()]


async def list_research(
    db: AsyncSession,
    *,
    topic: str | None = None,
    item_type: str | None = None,
    q: str | None = None,
) -> list[ResearchItem]:
    stmt = select(ResearchItem)
    if topic:
        stmt = stmt.where(ResearchItem.topic == topic)
    if item_type:
        stmt = stmt.where(ResearchItem.item_type == item_type)
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(
            ResearchItem.title.ilike(like)
            | ResearchItem.summary.ilike(like)
            | ResearchItem.citation.ilike(like)
        )
    stmt = stmt.order_by(ResearchItem.topic, ResearchItem.title)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_research_item(db: AsyncSession, item_id: uuid.UUID) -> ResearchItem | None:
    return await db.get(ResearchItem, item_id)
