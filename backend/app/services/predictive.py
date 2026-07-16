"""Predictive Modelling / case intelligence: given a description of a new or
incoming matter, surface the firm's own related past matters (ethical-wall
filtered, same SQL path as search) and related external legal research, then
ask the LLM to synthesize a grounded brief citing both.

Same discipline as retrieval.py: if nothing crosses the relevance threshold,
return the fixed "no insight" text and make no LLM call. This is explicitly
NOT an outcome predictor — no score, probability, or win/loss forecast is
ever produced; the LLM prompt forbids it (see services/llm.py).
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
from app.models import Document, Matter
from app.services import research as research_service
from app.services.embeddings import get_embedder
from app.services.llm import (
    NO_INSIGHT_TEXT,
    MatterSource,
    ResearchSource,
    get_llm,
)

_M_MARKER_RE = re.compile(r"\[M(\d+)\]")
_R_MARKER_RE = re.compile(r"\[R(\d+)\]")


@dataclass
class CurrentUser:
    id: uuid.UUID
    firm_id: uuid.UUID
    role: str


@dataclass
class RelatedMatter:
    marker: str
    matter_id: uuid.UUID
    matter_title: str
    matter_type: str | None
    is_restricted: bool
    document_id: uuid.UUID
    filename: str
    page_start: int | None
    page_end: int | None
    snippet: str
    score: float


@dataclass
class RelatedResearch:
    marker: str
    item_id: uuid.UUID
    title: str
    citation: str
    item_type: str
    court: str | None
    source_name: str
    source_url: str
    topic: str
    score: float


@dataclass
class PredictiveResult:
    description: str
    had_insight: bool
    brief: str
    related_matters: list[RelatedMatter]
    related_research: list[RelatedResearch]


def _snippet(text: str, limit: int = 280) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


async def analyze(db: AsyncSession, user: CurrentUser, description: str) -> PredictiveResult:
    description = description.strip()
    embedder = get_embedder()
    qvec = await asyncio.to_thread(embedder.embed_query, description)

    # 1. Firm's own related matters — ethical wall applies exactly as in search.
    matter_ids = await access.accessible_matter_ids(
        db, firm_id=user.firm_id, user_id=user.id, role=user.role
    )
    raw_matter_rows = []
    if matter_ids:
        raw_matter_rows = await access.vector_search(
            db,
            firm_id=user.firm_id,
            accessible_matter_ids=matter_ids,
            query_vec=qvec,
            k=20,
        )

    # Deduplicate to the single best-scoring chunk per matter, top 5 matters.
    best_by_matter: dict[uuid.UUID, dict] = {}
    for r in raw_matter_rows:
        mid = r["matter_id"]
        if mid not in best_by_matter or r["score"] > best_by_matter[mid]["score"]:
            best_by_matter[mid] = r
    top_matter_rows = sorted(
        best_by_matter.values(), key=lambda r: r["score"], reverse=True
    )[:5]
    top_matter_rows = [
        r for r in top_matter_rows if r["score"] >= settings.relevance_threshold
    ]

    # 2. External legal research — unwalled, public.
    raw_research_rows = await research_service.vector_search_research(db, qvec, k=6)
    top_research_rows = [
        r for r in raw_research_rows if r["score"] >= settings.relevance_threshold
    ]

    if not top_matter_rows and not top_research_rows:
        return PredictiveResult(
            description=description,
            had_insight=False,
            brief=NO_INSIGHT_TEXT,
            related_matters=[],
            related_research=[],
        )

    # Resolve matter titles + document filenames for the matched chunks.
    matter_lookup: dict[uuid.UUID, Matter] = {}
    doc_lookup: dict[uuid.UUID, Document] = {}
    if top_matter_rows:
        mids = list({r["matter_id"] for r in top_matter_rows})
        dids = list({r["document_id"] for r in top_matter_rows})
        for m in (await db.execute(select(Matter).where(Matter.id.in_(mids)))).scalars():
            matter_lookup[m.id] = m
        for d in (await db.execute(select(Document).where(Document.id.in_(dids)))).scalars():
            doc_lookup[d.id] = d

    related_matters: list[RelatedMatter] = []
    matter_sources: list[MatterSource] = []
    for i, r in enumerate(top_matter_rows, start=1):
        marker = f"M{i}"
        matter = matter_lookup.get(r["matter_id"])
        doc = doc_lookup.get(r["document_id"])
        related_matters.append(
            RelatedMatter(
                marker=marker,
                matter_id=r["matter_id"],
                matter_title=matter.title if matter else "Unknown matter",
                matter_type=matter.matter_type if matter else None,
                is_restricted=matter.is_restricted if matter else False,
                document_id=r["document_id"],
                filename=doc.filename if doc else "unknown",
                page_start=r["page_start"],
                page_end=r["page_end"],
                snippet=_snippet(r["content"]),
                score=float(r["score"]),
            )
        )
        matter_sources.append(
            MatterSource(
                marker=marker,
                matter_title=matter.title if matter else "Unknown matter",
                filename=doc.filename if doc else "unknown",
                page_start=r["page_start"],
                page_end=r["page_end"],
                content=r["content"],
            )
        )

    related_research: list[RelatedResearch] = []
    research_sources: list[ResearchSource] = []
    for i, r in enumerate(top_research_rows, start=1):
        marker = f"R{i}"
        related_research.append(
            RelatedResearch(
                marker=marker,
                item_id=r["id"],
                title=r["title"],
                citation=r["citation"],
                item_type=r["item_type"],
                court=r["court"],
                source_name=r["source_name"],
                source_url=r["source_url"],
                topic=r["topic"],
                score=float(r["score"]),
            )
        )
        research_sources.append(
            ResearchSource(
                marker=marker,
                title=r["title"],
                citation=r["citation"],
                summary=r["summary"],
            )
        )

    llm = get_llm()
    brief = await asyncio.to_thread(
        llm.synthesize_case_intelligence, description, matter_sources, research_sources
    )

    if brief.strip() == NO_INSIGHT_TEXT:
        return PredictiveResult(
            description=description,
            had_insight=False,
            brief=NO_INSIGHT_TEXT,
            related_matters=[],
            related_research=[],
        )

    # Only surface citations the brief actually used.
    used_m = {int(m) for m in _M_MARKER_RE.findall(brief)}
    used_r = {int(m) for m in _R_MARKER_RE.findall(brief)}
    filtered_matters = [m for m in related_matters if int(m.marker[1:]) in used_m] or related_matters
    filtered_research = [r for r in related_research if int(r.marker[1:]) in used_r] or related_research

    return PredictiveResult(
        description=description,
        had_insight=True,
        brief=brief,
        related_matters=filtered_matters,
        related_research=filtered_research,
    )
