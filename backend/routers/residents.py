from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from database import fudosan
from models.resident import Resident, ResidentCreate, ResidentUpdate

router = APIRouter(prefix="/residents", tags=["residents"])


@router.get("", response_model=List[dict])
def list_residents(property_id: Optional[UUID] = Query(default=None)):
    try:
        query = fudosan.table("residents").select("*")
        if property_id:
            query = query.eq("property_id", str(property_id))
        result = query.execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=dict, status_code=201)
def create_resident(body: ResidentCreate):
    try:
        data = body.model_dump(exclude_none=True)
        # UUID と date を文字列に変換
        if "property_id" in data:
            data["property_id"] = str(data["property_id"])
        if "move_in_date" in data:
            data["move_in_date"] = str(data["move_in_date"])
        result = fudosan.table("residents").insert(data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{resident_id}", response_model=dict)
def get_resident(resident_id: UUID):
    try:
        result = (
            fudosan.table("residents")
            .select("*")
            .eq("id", str(resident_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Resident not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{resident_id}", response_model=dict)
def update_resident(resident_id: UUID, body: ResidentUpdate):
    try:
        data = body.model_dump(exclude_none=True)
        if not data:
            raise HTTPException(status_code=400, detail="No fields to update")
        if "property_id" in data:
            data["property_id"] = str(data["property_id"])
        if "move_in_date" in data:
            data["move_in_date"] = str(data["move_in_date"])
        result = (
            fudosan.table("residents")
            .update(data)
            .eq("id", str(resident_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Resident not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{resident_id}", status_code=204)
def delete_resident(resident_id: UUID):
    try:
        result = (
            fudosan.table("residents")
            .delete()
            .eq("id", str(resident_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Resident not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
