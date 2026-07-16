from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class MatterCreate(BaseModel):
    title: str
    client_name: str | None = None
    matter_type: str | None = None
    jurisdiction: str | None = None
    status: Literal["open", "closed"] = "closed"
    is_restricted: bool = False
    opened_at: date | None = None
    closed_at: date | None = None


class MatterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    firm_id: uuid.UUID
    title: str
    client_name: str | None
    matter_type: str | None
    jurisdiction: str | None
    status: Literal["open", "closed"]
    is_restricted: bool
    opened_at: date | None
    closed_at: date | None
    created_at: datetime


class GrantAccessRequest(BaseModel):
    user_id: uuid.UUID


class MatterAccessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    matter_id: uuid.UUID
    user_id: uuid.UUID
    granted_at: datetime
