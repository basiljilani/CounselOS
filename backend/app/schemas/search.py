from __future__ import annotations

import uuid

from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str


class Citation(BaseModel):
    marker: str  # 'S1', 'S2', ...
    document_id: uuid.UUID
    filename: str
    page_start: int | None
    page_end: int | None
    snippet: str
    score: float


class SearchResponse(BaseModel):
    query: str
    had_answer: bool
    answer: str
    citations: list[Citation] = []
