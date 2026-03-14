from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class PropertyCreate(BaseModel):
    name: str
    address: str
    type: Optional[str] = None
    total_units: Optional[int] = None
    built_year: Optional[int] = None
    owner_name: Optional[str] = None
    owner_contact: Optional[str] = None
    ev_charger: Optional[bool] = False
    ev_requested: Optional[bool] = False
    notes: Optional[str] = None


class PropertyUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    type: Optional[str] = None
    total_units: Optional[int] = None
    built_year: Optional[int] = None
    owner_name: Optional[str] = None
    owner_contact: Optional[str] = None
    ev_charger: Optional[bool] = None
    ev_requested: Optional[bool] = None
    notes: Optional[str] = None


class Property(PropertyCreate):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
