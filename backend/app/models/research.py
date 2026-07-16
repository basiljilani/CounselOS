from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import Date, DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.config import settings
from app.database import Base


class ResearchItem(Base):
    """External legal research library: verified case law and legislation
    sourced from AustLII / NSW Caselaw / NSW Legislation (see
    app/services/research_data.py for the curated, source-attributed content).

    Deliberately NOT firm/matter-scoped and NOT behind the ethical wall — this
    is public legal knowledge (case law, statute), not client work product, so
    every authenticated user regardless of role or matter access can search it.
    Embeddings power both the Research page search and the Predictive
    Modelling case-intelligence brief.
    """

    __tablename__ = "research_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    citation: Mapped[str] = mapped_column(String, nullable=False)
    # 'case' | 'legislation'
    item_type: Mapped[str] = mapped_column(String, nullable=False)
    court: Mapped[str | None] = mapped_column(String)
    jurisdiction: Mapped[str] = mapped_column(String, nullable=False, server_default="NSW")
    decided_date: Mapped[date | None] = mapped_column(Date)
    source_name: Mapped[str] = mapped_column(String, nullable=False)
    source_url: Mapped[str] = mapped_column(String, nullable=False)
    # Matches the matter_type taxonomy used on `matters` so relevance to a
    # firm's own matters is straightforward, e.g. 'commercial_lease','strata'.
    topic: Mapped[str] = mapped_column(String, nullable=False)
    summary: Mapped[str] = mapped_column(String, nullable=False)
    tags: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, server_default="[]")
    embedding: Mapped[list[float]] = mapped_column(
        Vector(settings.embedding_dim), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
