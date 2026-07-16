"""Ethical-wall enforcement. THIS IS THE PRODUCT.

Access control is enforced *inside the SQL*, not in the UI or a Python filter.
There is deliberately no code path that reads a chunk without the
`matter_id = ANY(:accessible_matter_ids)` predicate applied in the same query.

Access rule (spec §4.1), in plain English:
  - Non-restricted matters are visible to partners/admins firm-wide.
  - ANY matter (restricted or not) is visible to a user with an explicit
    matter_access grant.
  - Associates see only matters explicitly granted to them.

RLS note: for MVP we enforce this in the query layer. Postgres Row-Level
Security on `chunks`/`matters` keyed to a per-request `SET app.user_id` would
harden this against a buggy call site — a good next step, out of MVP scope.
"""
from __future__ import annotations

import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

# ── SQL: accessible matter ids for a user ────────────────────────────────
ACCESSIBLE_MATTERS_SQL = text(
    """
    SELECT m.id FROM matters m
    WHERE m.firm_id = :firm_id
      AND (
            (m.is_restricted = false AND :role IN ('partner','admin'))
         OR EXISTS (SELECT 1 FROM matter_access ma
                    WHERE ma.matter_id = m.id AND ma.user_id = :user_id)
          );
    """
)

# ── SQL: access-filtered ANN search — the ONLY way search reads chunks ───
# The ethical wall lives in the WHERE clause. The query vector is passed as a
# text literal and cast to `vector` so it works identically across the async
# (asyncpg) and sync (psycopg) drivers.
VECTOR_SEARCH_SQL = text(
    """
    SELECT c.id, c.document_id, c.matter_id, c.content, c.page_start, c.page_end,
           1 - (c.embedding <=> (:query_vec)::vector) AS score
    FROM chunks c
    WHERE c.firm_id = :firm_id
      AND c.matter_id = ANY(:accessible_matter_ids)
    ORDER BY c.embedding <=> (:query_vec)::vector
    LIMIT :k;
    """
)


def format_vector(vec: list[float]) -> str:
    """pgvector text form: '[0.1,0.2,...]'."""
    return "[" + ",".join(repr(float(x)) for x in vec) + "]"


async def accessible_matter_ids(
    db: AsyncSession, *, firm_id: uuid.UUID, user_id: uuid.UUID, role: str
) -> list[uuid.UUID]:
    result = await db.execute(
        ACCESSIBLE_MATTERS_SQL,
        {"firm_id": firm_id, "user_id": user_id, "role": role},
    )
    return [row[0] for row in result.all()]


async def can_access(
    db: AsyncSession,
    *,
    firm_id: uuid.UUID,
    user_id: uuid.UUID,
    role: str,
    matter_id: uuid.UUID,
) -> bool:
    ids = await accessible_matter_ids(
        db, firm_id=firm_id, user_id=user_id, role=role
    )
    return matter_id in ids


async def vector_search(
    db: AsyncSession,
    *,
    firm_id: uuid.UUID,
    accessible_matter_ids: list[uuid.UUID],
    query_vec: list[float],
    k: int,
) -> list[dict]:
    """Access-filtered nearest-neighbour search. Returns rows ordered by
    descending cosine similarity (`score`), highest first."""
    if not accessible_matter_ids:
        return []
    result = await db.execute(
        VECTOR_SEARCH_SQL,
        {
            "firm_id": firm_id,
            "accessible_matter_ids": accessible_matter_ids,
            "query_vec": format_vector(query_vec),
            "k": k,
        },
    )
    return [dict(row._mapping) for row in result.all()]
