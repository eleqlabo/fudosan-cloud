import os
from datetime import date, timedelta

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from database import fudosan


def get_upcoming_renewals(days: int = 60) -> list:
    """契約終了日まで days 日以内のアクティブな契約を取得"""
    target_date = date.today() + timedelta(days=days)
    try:
        result = (
            fudosan.table("contracts")
            .select("*, residents(name, email), properties(name, owner_contact)")
            .eq("status", "active")
            .lte("end_date", str(target_date))
            .gte("end_date", str(date.today()))
            .order("end_date")
            .execute()
        )
        return result.data
    except Exception as e:
        print(f"Error fetching upcoming renewals: {e}")
        return []


def _send_reminder_email(contract: dict, days_until: int):
    """SendGrid でリマインダーメールを送信"""
    notify_email = os.getenv("ELEQLABO_NOTIFY_EMAIL")
    sendgrid_key = os.getenv("SENDGRID_API_KEY")
    if not notify_email or not sendgrid_key:
        return

    resident_name = ""
    property_name = ""
    resident_email = notify_email

    if contract.get("residents"):
        r = contract["residents"]
        resident_name = r.get("name", "")
        if r.get("email"):
            resident_email = r["email"]

    if contract.get("properties"):
        property_name = contract["properties"].get("name", "")

    subject = f"【契約更新リマインダー】{property_name} - {resident_name} 様の契約が{days_until}日後に終了します"
    body = f"""契約更新のリマインダーです。

物件名: {property_name}
居住者名: {resident_name}
契約終了日: {contract.get('end_date')}
あと {days_until} 日で契約終了となります。

更新手続きをご確認ください。
"""
    message = Mail(
        from_email=notify_email,
        to_emails=[notify_email, resident_email],
        subject=subject,
        plain_text_content=body,
    )
    try:
        sg = SendGridAPIClient(sendgrid_key)
        sg.send(message)
    except Exception as e:
        print(f"SendGrid error: {e}")


def send_renewal_reminders():
    """60日前・30日前・14日前の契約にリマインダーメールを送信"""
    today = date.today()
    reminder_thresholds = [60, 30, 14]

    for days in reminder_thresholds:
        target_date = today + timedelta(days=days)
        try:
            result = (
                fudosan.table("contracts")
                .select("*, residents(name, email), properties(name, owner_contact)")
                .eq("status", "active")
                .eq("reminder_sent", False)
                .eq("end_date", str(target_date))
                .execute()
            )
            contracts = result.data
        except Exception as e:
            print(f"Error fetching contracts for {days}-day reminder: {e}")
            continue

        for contract in contracts:
            _send_reminder_email(contract, days)
            try:
                fudosan.table("contracts").update({"reminder_sent": True}).eq(
                    "id", contract["id"]
                ).execute()
            except Exception as e:
                print(f"Error updating reminder_sent for contract {contract['id']}: {e}")

    print("Renewal reminders sent successfully.")
