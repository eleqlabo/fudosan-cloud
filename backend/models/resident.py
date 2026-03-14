from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ResidentCreate(BaseModel):
    property_id: Optional[UUID] = None
    unit_number: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    move_in_date: Optional[date] = None
    notes: Optional[str] = None


class ResidentUpdate(BaseModel):
    property_id: Optional[UUID] = None
    unit_number: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    move_in_date: Optional[date] = None
    notes: Optional[str] = None


class Resident(ResidentCreate):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
