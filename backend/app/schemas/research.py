from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

ItemType = Literal["case", "legislation"]


class ResearchItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    citation: str
    item_type: ItemType
    court: str | None
    jurisdiction: str
    decided_date: date | None
    source_name: str
    source_url: str
    topic: str
    summary: str
    tags: list[Any] = []
    created_at: datetime


class ResearchSearchResult(ResearchItemOut):
    score: float


class ResearchTopicCount(BaseModel):
    topic: str
    count: int
