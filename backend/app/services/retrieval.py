"""The grounded search pipeline (spec §8) — the critical path.

Guarantees enforced here:
  - Ethical wall: only chunks from accessible matters are ever read
    (core.access.vector_search applies the SQL filter).
  - No guessing: if retrieval is empty or below RELEVANCE_THRESHOLD, we return
    the exact NO_ANSWER string and make NO LLM call.
  - Every answer is auditable: query + citations + an audit_log row are written.
"""
from __future__ import annotations

import asyncio
import re
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core import access
from app.models import AuditLog, Document, Query, QueryCitation
from app.services.embeddings import get_embedder
from app.services.llm import NO_ANSWER_TEXT, Source, get_llm

_MARKER_RE = re.compile(r"\[S(\d+)\]")


@dataclass
class CurrentUser:
    id: uuid.UUID
    firm_id: uuid.UUID
    role: str


@dataclass
class CitationResult:
    marker: str
    document_id: uuid.UUID
    filename: str
    page_start: int | None
    page_end: int | None
    snippet: str
    score: float


@dataclass
class SearchResult:
    query: str
    had_answer: bool
    answer: str
    citations: list[CitationResult]


def _snippet(text: str, limit: int = 320) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


async def search(db: AsyncSession, user: CurrentUser, query_text: str) -> SearchResult:
    query_text = query_text.strip()

    # 1-2. Resolve the ethical wall.
    matter_ids = await access.accessible_matter_ids(
        db, firm_id=user.firm_id, user_id=user.id, role=user.role
    )
    if not matter_ids:
        return await _no_answer(db, user, query_text)

    # 3. Embed the query LOCALLY (offloaded so we don't block the event loop).
    embedder = get_embedder()
    qvec = await asyncio.to_thread(embedder.embed_query, query_text)

    # 4. Access-filtered ANN search.
    rows = await access.vector_search(
        db,
        firm_id=user.firm_id,
        accessible_matter_ids=matter_ids,
        query_vec=qvec,
        k=settings.retrieval_k,
    )

    # 5. Threshold gate — below floor or no rows => no answer, NO LLM call.
    if not rows or rows[0]["score"] < settings.relevance_threshold:
        return await _no_answer(db, user, query_text)

    # Resolve filenames for the retrieved chunks.
    doc_ids = list({r["document_id"] for r in rows})
    fn_result = await db.execute(
        select(Document.id, Document.filename).where(Document.id.in_(doc_ids))
    )
    filenames = {did: name for did, name in fn_result.all()}

    sources = [
        Source(
            marker=f"S{i}",
            filename=filenames.get(r["document_id"], "unknown"),
            page_start=r["page_start"],
            page_end=r["page_end"],
            content=r["content"],
        )
        for i, r in enumerate(rows, start=1)
    ]

    # 6. Strict grounded synthesis (offloaded — network/inference bound).
    llm = get_llm()
    answer = await asyncio.to_thread(llm.synthesize, query_text, sources)

    # If the model returned the exact no-answer string, treat as no answer.
    if answer.strip() == NO_ANSWER_TEXT:
        return await _no_answer(db, user, query_text)

    # 7. Map [S#] markers actually used back to their rows.
    used = _used_markers(answer, len(rows))
    citations: list[CitationResult] = []
    for i in used:
        r = rows[i - 1]
        citations.append(
            CitationResult(
                marker=f"S{i}",
                document_id=r["document_id"],
                filename=filenames.get(r["document_id"], "unknown"),
                page_start=r["page_start"],
                page_end=r["page_end"],
                snippet=_snippet(r["content"]),
                score=float(r["score"]),
            )
        )

    # 8. Persist query + citations + audit.
    q = Query(
        firm_id=user.firm_id,
        user_id=user.id,
        query_text=query_text,
        answer_text=answer,
        had_answer=True,
    )
    db.add(q)
    await db.flush()  # populate q.id
    for rank, i in enumerate(used, start=1):
        r = rows[i - 1]
        db.add(
            QueryCitation(
                query_id=q.id,
                chunk_id=r["id"],
                document_id=r["document_id"],
                rank=rank,
                score=float(r["score"]),
            )
        )
    db.add(
        AuditLog(
            firm_id=user.firm_id,
            user_id=user.id,
            action="search",
            entity_type="query",
            entity_id=q.id,
            audit_metadata={"had_answer": True, "citations": len(citations)},
        )
    )
    await db.commit()

    return SearchResult(
        query=query_text, had_answer=True, answer=answer, citations=citations
    )


def _used_markers(answer: str, n_rows: int) -> list[int]:
    """Ordered, de-duplicated marker indices referenced in the answer that map
    to a real retrieved row."""
    seen: list[int] = []
    for m in _MARKER_RE.finditer(answer):
        i = int(m.group(1))
        if 1 <= i <= n_rows and i not in seen:
            seen.append(i)
    return seen


async def _no_answer(
    db: AsyncSession, user: CurrentUser, query_text: str
) -> SearchResult:
    q = Query(
        firm_id=user.firm_id,
        user_id=user.id,
        query_text=query_text,
        answer_text=None,
        had_answer=False,
    )
    db.add(q)
    await db.flush()
    db.add(
        AuditLog(
            firm_id=user.firm_id,
            user_id=user.id,
            action="search",
            entity_type="query",
            entity_id=q.id,
            audit_metadata={"had_answer": False},
        )
    )
    await db.commit()
    return SearchResult(
        query=query_text, had_answer=False, answer=NO_ANSWER_TEXT, citations=[]
    )
