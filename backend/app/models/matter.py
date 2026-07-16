from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import ENUM, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

matter_status_enum = ENUM(
    "open", "closed", name="matter_status", create_type=False
)


class Matter(Base):
    __tablename__ = "matters"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    firm_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("firms.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    client_name: Mapped[str | None] = mapped_column(String)
    matter_type: Mapped[str | None] = mapped_column(String)
    jurisdiction: Mapped[str | None] = mapped_column(String)
    status: Mapped[str] = mapped_column(
        matter_status_enum, nullable=False, server_default="closed"
    )
    # TRUE = ethical wall (grant-only, not visible firm-wide even to partners).
    is_restricted: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    opened_at: Mapped[date | None] = mapped_column(Date)
    closed_at: Mapped[date | None] = mapped_column(Date)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    firm: Mapped["Firm"] = relationship(back_populates="matters")  # noqa: F821
    access_grants: Mapped[list["MatterAccess"]] = relationship(
        back_populates="matter", cascade="all, delete-orphan"
    )


class MatterAccess(Base):
    """Ethical-wall allow-list. A row here grants a user access to a matter,
    regardless of role or the matter's `is_restricted` flag."""

    __tablename__ = "matter_access"

    matter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("matters.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    granted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    matter: Mapped["Matter"] = relationship(
        back_populates="access_grants", foreign_keys=[matter_id]
    )
