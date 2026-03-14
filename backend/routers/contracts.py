from datetime import date, timedelta
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from database import fudosan
from models.contract import Contract, ContractCreate, ContractUpdate

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.get("/upcoming", response_model=List[dict])
def get_upcoming_contracts(days: int = Query(default=60)):
    try:
        target_date = date.today() + timedelta(days=days)
        result = (
            fudosan.table("contracts")
            .select("*, residents(name, email), properties(name)")
            .eq("status", "active")
            .lte("end_date", str(target_date))
            .gte("end_date", str(date.today()))
            .order("end_date")
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[dict])
def list_contracts(status: Optional[str] = Query(default=None)):
    try:
        query = fudosan.table("contracts").select("*, residents(name), properties(name)")
        if status:
            query = query.eq("status", status)
        result = query.order("end_date").execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=dict, status_code=201)
def create_contract(body: ContractCreate):
    try:
        data = body.model_dump(exclude_none=True)
        if "resident_id" in data:
            data["resident_id"] = str(data["resident_id"])
        if "property_id" in data:
            data["property_id"] = str(data["property_id"])
        if "start_date" in data:
            data["start_date"] = str(data["start_date"])
        if "end_date" in data:
            data["end_date"] = str(data["end_date"])
        result = fudosan.table("contracts").insert(data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{contract_id}", response_model=dict)
def get_contract(contract_id: UUID):
    try:
        result = (
            fudosan.table("contracts")
            .select("*, residents(name, email), properties(name)")
            .eq("id", str(contract_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Contract not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{contract_id}", response_model=dict)
def update_contract(contract_id: UUID, body: ContractUpdate):
    try:
        data = body.model_dump(exclude_none=True)
        if not data:
            raise HTTPException(status_code=400, detail="No fields to update")
        if "resident_id" in data:
            data["resident_id"] = str(data["resident_id"])
        if "property_id" in data:
            data["property_id"] = str(data["property_id"])
        if "start_date" in data:
            data["start_date"] = str(data["start_date"])
        if "end_date" in data:
            data["end_date"] = str(data["end_date"])
        result = (
            fudosan.table("contracts")
            .update(data)
            .eq("id", str(contract_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Contract not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{contract_id}", status_code=204)
def delete_contract(contract_id: UUID):
    try:
        result = (
            fudosan.table("contracts")
            .delete()
            .eq("id", str(contract_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Contract not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
