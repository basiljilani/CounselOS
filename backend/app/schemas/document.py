from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

DocumentStatus = Literal[
    "pending", "parsing", "chunking", "embedding", "indexed", "failed"
]


class DocumentMetadataOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    summary: str | None = None
    doc_type: str | None = None
    parties: list[Any] = []
    tags: list[Any] = []
    suggested_by: str = "llm"
    is_verified: bool = False
    verified_by: uuid.UUID | None = None
    verified_at: datetime | None = None


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    matter_id: uuid.UUID
    filename: str
    mime_type: str
    file_size: int
    page_count: int | None
    status: DocumentStatus
    error_message: str | None
    created_at: datetime
    indexed_at: datetime | None


class DocumentDetailOut(DocumentOut):
    doc_metadata: DocumentMetadataOut | None = None


class MetadataVerifyRequest(BaseModel):
    """Lawyer confirms/edits the LLM-suggested metadata. Flips is_verified."""

    summary: str | None = None
    doc_type: str | None = None
    parties: list[Any] | None = None
    tags: list[Any] | None = None
