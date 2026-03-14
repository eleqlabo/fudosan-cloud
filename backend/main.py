from datetime import date, timedelta

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import fudosan
from routers import ai_reply, contracts, ev_request, properties, residents

app = FastAPI(title="Fudosan Cloud API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(properties.router)
app.include_router(residents.router)
app.include_router(contracts.router)
app.include_router(ai_reply.router)
app.include_router(ev_request.router)


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/dashboard/summary")
def dashboard_summary():
    try:
        # 管理物件数
        prop_result = fudosan.table("properties").select("id", count="exact").execute()
        property_count = prop_result.count if prop_result.count is not None else len(prop_result.data)

        # 入居者数
        res_result = fudosan.table("residents").select("id", count="exact").execute()
        resident_count = res_result.count if res_result.count is not None else len(res_result.data)

        # 今月の問い合わせ件数
        today = date.today()
        first_of_month = today.replace(day=1)
        inq_result = (
            fudosan.table("inquiries")
            .select("id", count="exact")
            .gte("created_at", str(first_of_month))
            .execute()
        )
        inquiry_count = inq_result.count if inq_result.count is not None else len(inq_result.data)

        # 60日以内に期限が来る契約数
        target_date = today + timedelta(days=60)
        contract_result = (
            fudosan.table("contracts")
            .select("id", count="exact")
            .eq("status", "active")
            .lte("end_date", str(target_date))
            .gte("end_date", str(today))
            .execute()
        )
        upcoming_contract_count = (
            contract_result.count
            if contract_result.count is not None
            else len(contract_result.data)
        )

        return {
            "property_count": property_count,
            "resident_count": resident_count,
            "inquiry_count_this_month": inquiry_count,
            "upcoming_contract_count": upcoming_contract_count,
        }

    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=str(e))
