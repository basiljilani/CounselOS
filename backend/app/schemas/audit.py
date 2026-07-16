from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: uuid.UUID
    firm_id: uuid.UUID
    user_id: uuid.UUID | None
    action: str
    entity_type: str | None
    entity_id: uuid.UUID | None
    # ORM attribute is `audit_metadata`; serialized to the client as `metadata`.
    metadata_: dict[str, Any] = Field(
        default_factory=dict,
        validation_alias="audit_metadata",
        serialization_alias="metadata",
    )
    created_at: datetime
