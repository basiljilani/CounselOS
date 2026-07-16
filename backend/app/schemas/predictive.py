from __future__ import annotations

import uuid

from pydantic import BaseModel


class PredictiveAnalyzeRequest(BaseModel):
    description: str


class RelatedMatterOut(BaseModel):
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


class RelatedResearchOut(BaseModel):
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


class PredictiveAnalyzeResponse(BaseModel):
    description: str
    had_insight: bool
    brief: str
    related_matters: list[RelatedMatterOut] = []
    related_research: list[RelatedResearchOut] = []
