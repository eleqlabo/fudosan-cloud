from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ContractCreate(BaseModel):
    resident_id: Optional[UUID] = None
    property_id: Optional[UUID] = None
    start_date: date
    end_date: date
    rent: Optional[int] = None
    deposit: Optional[int] = None
    key_money: Optional[int] = None
    status: Optional[str] = "active"
    reminder_sent: Optional[bool] = False


class ContractUpdate(BaseModel):
    resident_id: Optional[UUID] = None
    property_id: Optional[UUID] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    rent: Optional[int] = None
    deposit: Optional[int] = None
    key_money: Optional[int] = None
    status: Optional[str] = None
    reminder_sent: Optional[bool] = None


class Contract(ContractCreate):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
