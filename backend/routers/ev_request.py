import os
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from database import fudosan

router = APIRouter(prefix="/ev-requests", tags=["ev_requests"])


class EvRequestCreate(BaseModel):
    property_id: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    parking_count: Optional[int] = None
    notes: Optional[str] = None


class EvRequestUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None


def _send_notification_email(ev_data: dict):
    notify_email = os.getenv("ELEQLABO_NOTIFY_EMAIL")
    sendgrid_key = os.getenv("SENDGRID_API_KEY")
    if not notify_email or not sendgrid_key:
        return

    property_name = ""
    if ev_data.get("property_id"):
        try:
            prop = (
                fudosan.table("properties")
                .select("name")
                .eq("id", ev_data["property_id"])
                .execute()
            )
            if prop.data:
                property_name = prop.data[0].get("name", "")
        except Exception:
            pass

    subject = "【EV充電器】新規設置申し込みが届きました"
    body = f"""EV充電器の設置申し込みが届きました。

物件名: {property_name}
担当者名: {ev_data.get('contact_name', '')}
メール: {ev_data.get('contact_email', '')}
電話: {ev_data.get('contact_phone', '')}
駐車台数: {ev_data.get('parking_count', '')}
備考: {ev_data.get('notes', '')}

管理画面よりご確認ください。
"""
    message = Mail(
        from_email=notify_email,
        to_emails=notify_email,
        subject=subject,
        plain_text_content=body,
    )
    try:
        sg = SendGridAPIClient(sendgrid_key)
        sg.send(message)
    except Exception as e:
        print(f"SendGrid error: {e}")


@router.post("", status_code=201)
def create_ev_request(body: EvRequestCreate):
    try:
        data = body.model_dump(exclude_none=True)
        result = fudosan.table("ev_requests").insert(data).execute()
        record = result.data[0]
        _send_notification_email(record)
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("")
def list_ev_requests():
    try:
        result = (
            fudosan.table("ev_requests")
            .select("*, properties(name)")
            .order("created_at", desc=True)
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{request_id}")
def update_ev_request(request_id: UUID, body: EvRequestUpdate):
    try:
        data = body.model_dump(exclude_none=True)
        if not data:
            raise HTTPException(status_code=400, detail="No fields to update")
        result = (
            fudosan.table("ev_requests")
            .update(data)
            .eq("id", str(request_id))
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="EV request not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
