from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException

from database import fudosan
from models.property import Property, PropertyCreate, PropertyUpdate

router = APIRouter(prefix="/properties", tags=["properties"])


@router.get("", response_model=List[dict])
def list_properties():
    try:
        result = fudosan.table("properties").select("*").execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=dict, status_code=201)
def create_property(body: PropertyCreate):
    try:
        data = body.model_dump(exclude_none=True)
        result = fudosan.table("properties").insert(data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{property_id}", response_model=dict)
def get_property(property_id: UUID):
    try:
        result = (
            fudosan.table("properties")
            .select("*")
            .eq("id", str(property_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Property not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{property_id}", response_model=dict)
def update_property(property_id: UUID, body: PropertyUpdate):
    try:
        data = body.model_dump(exclude_none=True)
        if not data:
            raise HTTPException(status_code=400, detail="No fields to update")
        result = (
            fudosan.table("properties")
            .update(data)
            .eq("id", str(property_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Property not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{property_id}", status_code=204)
def delete_property(property_id: UUID):
    try:
        result = (
            fudosan.table("properties")
            .delete()
            .eq("id", str(property_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Property not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
