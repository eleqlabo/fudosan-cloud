import os
from typing import Optional
from uuid import UUID

import anthropic
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database import fudosan
from utils.claude_client import create_message_with_retry

router = APIRouter(prefix="/ai-reply", tags=["ai_reply"])

SYSTEM_PROMPT = """あなたは不動産管理会社のAIアシスタントです。
入居者からの問い合わせに対して、丁寧・迅速・的確な返信案を作成してください。

【対応方針】
- 共感を示してから解決策を提示する
- 具体的な次のアクション（いつまでに・誰が・何をするか）を明記する
- 法的リスクのある内容（立ち退き・敷金返還等）は「担当者に確認の上ご連絡します」と返す
- 返信は200〜400文字程度"""

CATEGORIES = ["設備故障", "騒音", "契約", "その他"]


class GenerateRequest(BaseModel):
    inquiry_content: str
    property_id: Optional[str] = None
    resident_id: Optional[str] = None


class ConfirmRequest(BaseModel):
    inquiry_id: str
    final_reply: str


class InquiryCreate(BaseModel):
    property_id: Optional[str] = None
    resident_id: Optional[str] = None
    content: str
    category: Optional[str] = None


def _get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


@router.post("/generate")
def generate_reply(body: GenerateRequest):
    try:
        client = _get_client()

        # 物件・居住者情報をコンテキストに注入
        context_parts = []
        if body.property_id:
            prop_result = (
                fudosan.table("properties")
                .select("name, address, type")
                .eq("id", body.property_id)
                .execute()
            )
            if prop_result.data:
                p = prop_result.data[0]
                context_parts.append(
                    f"物件情報: {p.get('name')} ({p.get('address')}, {p.get('type', '')})"
                )

        if body.resident_id:
            res_result = (
                fudosan.table("residents")
                .select("name, unit_number")
                .eq("id", body.resident_id)
                .execute()
            )
            if res_result.data:
                r = res_result.data[0]
                context_parts.append(
                    f"居住者情報: {r.get('name')} (部屋番号: {r.get('unit_number')})"
                )

        context_text = "\n".join(context_parts)
        user_message = (
            f"{context_text}\n\n問い合わせ内容:\n{body.inquiry_content}"
            if context_text
            else f"問い合わせ内容:\n{body.inquiry_content}"
        )

        # カテゴリ判定
        category_response = create_message_with_retry(
            client,
            model="claude-opus-4-5",
            max_tokens=50,
            system=(
                "次の問い合わせを以下のカテゴリのうち1つに分類してください。"
                "カテゴリ名のみ返してください: 設備故障, 騒音, 契約, その他"
            ),
            messages=[{"role": "user", "content": body.inquiry_content}],
        )
        category = category_response.content[0].text.strip()
        if category not in CATEGORIES:
            category = "その他"

        # 返信案生成（system に cache_control: ephemeral を適用）
        reply_response = create_message_with_retry(
            client,
            model="claude-opus-4-5",
            max_tokens=600,
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_message}],
        )
        ai_reply = reply_response.content[0].text.strip()

        return {
            "category": category,
            "ai_reply": ai_reply,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/confirm")
def confirm_reply(body: ConfirmRequest):
    try:
        result = (
            fudosan.table("inquiries")
            .update({"final_reply": body.final_reply, "status": "replied"})
            .eq("id", body.inquiry_id)
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Inquiry not found")
        return result.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/inquiries", status_code=201)
def create_inquiry(body: InquiryCreate):
    try:
        data = body.model_dump(exclude_none=True)
        result = fudosan.table("inquiries").insert(data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/inquiries")
def list_inquiries(status: Optional[str] = None):
    try:
        query = fudosan.table("inquiries").select(
            "*, residents(name), properties(name)"
        )
        if status:
            query = query.eq("status", status)
        result = query.order("created_at", desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
