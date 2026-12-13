"""Admin Dashboard, Analytics, Customer Monitoring & Admin Management controller."""
import csv
import io
import re
from datetime import datetime, timezone

from fastapi import HTTPException, Response
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from ..middleware.auth import hash_password, is_valid_email, validate_password_strength
from ..models.schemas import RegisterRequest
from ..services import admin_service


def get_overview(db: Database) -> dict:
    return admin_service.overview(db)


def get_dashboard(days: int, db: Database) -> dict:
    return admin_service.dashboard(db, days)


def get_order_status(db: Database) -> list[dict]:
    return admin_service.order_status(db)


def get_top_products(limit: int, db: Database) -> list[dict]:
    return admin_service.top_products(db, limit)


def get_report(period: str, start, end, db: Database) -> dict:
    return admin_service.report(db, period, start, end)


def export_report(period: str, start, end, db: Database) -> Response:
    data = admin_service.report(db, period, start, end)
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


def get_customers(search: str, activity: str, page: int, size: int, db: Database) -> dict:
    return admin_service.list_customers(db, search.strip(), activity, page, size)


def get_customer(customer_id: str, db: Database) -> dict:
    customer = admin_service.customer_detail(db, customer_id)
    if customer is None:
        raise HTTPException(404, "Customer not found")
    return customer


def create_admin_account(payload: RegisterRequest, db: Database) -> dict:
    email = payload.email.strip().lower()
    name = payload.name.strip()
    phone = re.sub(r"\s+", "", payload.phone or "").strip()
    if len(name) < 2:
        raise HTTPException(400, "Name must be at least 2 characters long.")
    if phone and not re.fullmatch(r"[0-9]{10}", phone):
        raise HTTPException(400, "Phone number must be a valid 10-digit number.")
    if not is_valid_email(email):
        raise HTTPException(400, "Please enter a valid email address.")
    pwd_error = validate_password_strength(payload.password, email, name)
    if pwd_error:
        raise HTTPException(400, pwd_error)

    now = datetime.now(timezone.utc)
    doc = {
        "name": name,
        "email": email,
        "phone": phone,
        "password_hash": hash_password(payload.password),
        "role": "admin",
        "tokenVersion": 0,
        "createdAt": now,
    }
    try:
        doc["_id"] = db.users.insert_one(doc).inserted_id
    except DuplicateKeyError:
        raise HTTPException(409, "An account with this email already exists.")

    return {
        "success": True,
        "admin": {
            "id": str(doc["_id"]),
            "name": doc["name"],
            "email": doc["email"],
            "phone": doc["phone"],
            "role": doc["role"],
        },
    }
