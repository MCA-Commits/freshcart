"""Admin Dashboard & Management routes (admin role required)."""
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import admin_controller
from ..middleware.auth import require_admin
from ..models.schemas import RegisterRequest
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
    return admin_controller.get_overview(db)


@router.get("/dashboard")
def get_dashboard(days: int = Query(30, ge=7, le=90), db: Database = Depends(get_db)):
    return admin_controller.get_dashboard(days, db)


@router.get("/order-status")
def get_order_status(db: Database = Depends(get_db)):
    return admin_controller.get_order_status(db)


@router.get("/top-products")
def get_top_products(limit: int = Query(5, ge=1, le=20), db: Database = Depends(get_db)):
    return admin_controller.get_top_products(limit, db)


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
    return admin_controller.get_report(*params, db)


@router.get("/reports/export")
def export_report(params=Depends(date_range), db: Database = Depends(get_db)):
    return admin_controller.export_report(*params, db)


@router.get("/customers")
def get_customers(
    search: str = Query("", max_length=100),
    activity: Literal["all", "active", "inactive", "no_orders"] = "all",
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return admin_controller.get_customers(search, activity, page, size, db)


@router.get("/customers/{customer_id}")
def get_customer(customer_id: str, db: Database = Depends(get_db)):
    return admin_controller.get_customer(customer_id, db)


@router.post("/admins", status_code=status.HTTP_201_CREATED)
def create_admin_account(payload: RegisterRequest, db: Database = Depends(get_db)):
    return admin_controller.create_admin_account(payload, db)
