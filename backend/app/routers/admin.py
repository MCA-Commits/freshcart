"""Admin Dashboard REST API under /api/admin (admin role required)."""
import csv
import io
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pymongo.database import Database

from ..auth import require_admin
from ..database import get_db
from ..services import admin_service

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Dashboard"],
    dependencies=[Depends(require_admin)],
)

Period = Literal["daily", "weekly", "monthly"]
DEFAULT_DAYS = {"daily": 30, "weekly": 84, "monthly": 365}


@router.get("/overview")
def get_overview(db: Database = Depends(get_db)):
    return admin_service.overview(db)


@router.get("/dashboard")
def get_dashboard(
    days: int = Query(30, ge=7, le=90),
    db: Database = Depends(get_db),
):
    return admin_service.dashboard(db, days)


@router.get("/order-status")
def get_order_status(db: Database = Depends(get_db)):
    return admin_service.order_status(db)


@router.get("/top-products")
def get_top_products(
    limit: int = Query(5, ge=1, le=20),
    db: Database = Depends(get_db),
):
    return admin_service.top_products(db, limit)


def date_range(
    period: Period = "daily",
    start: date | None = Query(None, alias="from"),
    end: date | None = Query(None, alias="to"),
):
    end = end or admin_service.today_local()
    start = start or end - timedelta(days=DEFAULT_DAYS[period] - 1)
    if start > end:
        raise HTTPException(400, "'from' must be on or before 'to'")
    if start.year < 2000 or end.year > 2100 or (end - start).days > 1100:
        raise HTTPException(
            400, "Choose a range of up to 3 years, between 2000 and 2100"
        )
    return period, start, end


@router.get("/reports")
def get_report(params=Depends(date_range), db: Database = Depends(get_db)):
    return admin_service.report(db, *params)


@router.get("/reports/export")
def export_report(params=Depends(date_range), db: Database = Depends(get_db)):
    data = admin_service.report(db, *params)
    out = io.StringIO()
    writer = csv.DictWriter(
        out, ["period_start", "orders", "cancelled", "revenue", "customers"]
    )
    writer.writeheader()
    writer.writerows(data["rows"])
    filename = f"freshcart_{data['period']}_{data['from']}_{data['to']}.csv"
    return Response(
        out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/customers")
def get_customers(
    search: str = Query("", max_length=100),
    activity: Literal["all", "active", "inactive", "no_orders"] = "all",
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return admin_service.list_customers(db, search.strip(), activity, page, size)


@router.get("/customers/{customer_id}")
def get_customer(customer_id: str, db: Database = Depends(get_db)):
    customer = admin_service.customer_detail(db, customer_id)
    if customer is None:
        raise HTTPException(404, "Customer not found")
    return customer
