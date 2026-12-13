from datetime import datetime, timedelta, timezone
import os

import mongomock
import pytest
from fastapi.testclient import TestClient

os.environ["JWT_SECRET"] = "test_jwt_secret_at_least_32_bytes_long!"

from app.middleware.auth import create_access_token, hash_password  # noqa: E402
from app.config.database import get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def admin_client():
    mongo_client = mongomock.MongoClient(tz_aware=True)
    db = mongo_client["freshcart_admin_test"]
    prev_overrides = dict(app.dependency_overrides)

    def _override():
        yield db

    app.dependency_overrides[get_db] = _override

    now = datetime.now(timezone.utc)
    admin_id = db.users.insert_one({
        "name": "Admin User",
        "email": "admin@freshcart.local",
        "phone": "9000000001",
        "password_hash": hash_password("Admin@1234"),
        "role": "admin",
        "tokenVersion": 0,
        "createdAt": now - timedelta(days=40),
    }).inserted_id
    c1_id = db.users.insert_one({
        "name": "Aarav Sharma",
        "email": "aarav@example.com",
        "phone": "9876543210",
        "password_hash": hash_password("Password123!"),
        "role": "customer",
        "tokenVersion": 0,
        "createdAt": now - timedelta(days=5),
    }).inserted_id
    c2_id = db.users.insert_one({
        "name": "Priya Nair",
        "email": "priya@example.com",
        "phone": "9845012345",
        "password_hash": hash_password("Password123!"),
        "role": "customer",
        "tokenVersion": 0,
        "createdAt": now - timedelta(days=60),
    }).inserted_id
    db.users.insert_one({
        "name": "Rohan Verma",
        "email": "rohan@example.com",
        "phone": "9886054321",
        "password_hash": hash_password("Password123!"),
        "role": "customer",
        "tokenVersion": 0,
        "createdAt": now - timedelta(days=2),
    })

    db.orders.insert_many([
        {
            "orderId": "ORD-101",
            "userId": c1_id,
            "products": [{"productName": "Alphonso Mangoes", "quantity": 2, "price": 180.0}],
            "totalAmount": 400.0,
            "orderStatus": "Delivered",
            "createdAt": now - timedelta(days=1),
        },
        {
            "orderId": "ORD-102",
            "userId": c2_id,
            "products": [{"productName": "Basmati Rice", "quantity": 3, "price": 90.0}],
            "totalAmount": 310.0,
            "orderStatus": "Confirmed",
            "createdAt": now - timedelta(days=45),
        },
        {
            "orderId": "ORD-103",
            "userId": c1_id,
            "products": [{"productName": "Toned Milk", "quantity": 1, "price": 68.0}],
            "totalAmount": 108.0,
            "orderStatus": "Cancelled",
            "createdAt": now - timedelta(days=2),
        },
    ])

    admin_token = create_access_token(admin_id, role="admin", token_version=0)
    customer_token = create_access_token(c1_id, role="customer", token_version=0)

    with TestClient(app) as client:
        yield {
            "client": client,
            "admin_headers": {"Authorization": f"Bearer {admin_token}"},
            "customer_headers": {"Authorization": f"Bearer {customer_token}"},
            "customer_id": str(c1_id),
        }

    app.dependency_overrides.clear()
    app.dependency_overrides.update(prev_overrides)
    mongo_client.close()


def test_admin_endpoints_enforce_authentication_and_role(admin_client):
    client = admin_client["client"]
    assert client.get("/api/admin/overview").status_code == 401
    assert (
        client.get("/api/admin/overview", headers=admin_client["customer_headers"]).status_code
        == 403
    )


def test_admin_overview_dashboard_customers_and_reports(admin_client):
    client = admin_client["client"]
    headers = admin_client["admin_headers"]

    overview = client.get("/api/admin/overview", headers=headers)
    assert overview.status_code == 200
    ov = overview.json()
    assert ov["total_customers"] == 3
    assert ov["total_orders"] == 2
    assert ov["cancelled_orders"] == 1
    assert ov["total_revenue"] == 710.0

    dash = client.get("/api/admin/dashboard?days=30", headers=headers)
    assert dash.status_code == 200
    d = dash.json()
    assert d["segments"] == {"active": 1, "inactive": 1, "no_orders": 1}
    assert d["top_products"][0]["name"] == "Basmati Rice"
    assert len(d["recent_orders"]) == 3

    active_list = client.get("/api/admin/customers?activity=active&search=Aarav", headers=headers)
    assert active_list.status_code == 200
    assert active_list.json()["total"] == 1
    assert active_list.json()["items"][0]["order_count"] == 1

    detail = client.get(f"/api/admin/customers/{admin_client['customer_id']}", headers=headers)
    assert detail.status_code == 200
    assert len(detail.json()["recent_orders"]) == 2

    export = client.get("/api/admin/reports/export?period=daily", headers=headers)
    assert export.status_code == 200
    assert "text/csv" in export.headers["content-type"]
    assert "period_start,orders,cancelled,revenue,customers" in export.text

    new_admin = client.post(
        "/api/admin/admins",
        headers=headers,
        json={
            "name": "Store Manager",
            "email": "manager@freshcart.local",
            "phone": "9000000099",
            "password": "ManagerPassword1!",
        },
    )
    assert new_admin.status_code == 201
    assert new_admin.json()["admin"]["role"] == "admin"

    # Public admin signup endpoint must NOT exist (admin creation is restricted)
    public_reg = client.post(
        "/api/auth/admin/register",
        json={
            "name": "Portal Admin",
            "email": "portaladmin@freshcart.local",
            "password": "AdminPassword1!",
        },
    )
    assert public_reg.status_code in (404, 405)

    # Customer cannot create an admin via /api/admin/admins
    assert (
        client.post(
            "/api/admin/admins",
            headers=admin_client["customer_headers"],
            json={
                "name": "Fake Admin",
                "email": "fake@freshcart.local",
                "password": "ManagerPassword1!",
            },
        ).status_code
        == 403
    )
