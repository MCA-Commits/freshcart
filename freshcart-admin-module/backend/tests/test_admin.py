from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, insert
from sqlalchemy.pool import StaticPool

from admin_dashboard import service
from admin_dashboard.db import get_db
from admin_dashboard.main import app
from admin_dashboard.tables import metadata, order_items, orders, products, users

SECRET = "test-secret-that-is-at-least-32-bytes-long"


def token(role="admin", hours=1, secret=SECRET):
    claims = {"sub": "1", "role": role, "exp": datetime.now(timezone.utc) + timedelta(hours=hours)}
    return {"Authorization": "Bearer " + jwt.encode(claims, secret, algorithm="HS256")}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", SECRET)
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    metadata.create_all(engine)
    now = service.utc_now()
    with engine.begin() as db:
        db.execute(insert(users), [
            {"id": i, "name": n, "email": f"{n}@example.com", "role": r, "created_at": now - timedelta(days=200)}
            for i, n, r in [(1, "boss", "admin"), (2, "active", "customer"),
                            (3, "old", "customer"), (4, "none", "customer")]])
        db.execute(insert(products), [{"id": 1, "name": "Milk"}])
        db.execute(insert(orders), [
            {"id": 1, "user_id": 2, "status": "delivered", "total_amount": 100, "created_at": now},
            {"id": 2, "user_id": 2, "status": "Cancelled", "total_amount": 999, "created_at": now},
            {"id": 3, "user_id": 3, "status": "delivered", "total_amount": 50, "created_at": now - timedelta(days=60)}])
        db.execute(insert(order_items), [
            {"order_id": i, "product_id": 1, "quantity": q, "unit_price": 50} for i, q in [(1, 2), (2, 9), (3, 1)]])

    def override():
        with engine.connect() as conn:
            yield conn

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def get(client, path, **kwargs):
    response = client.get("/api/admin" + path, headers=token(), **kwargs)
    assert response.status_code == 200, response.text
    return response


def test_admin_only(client):
    url = "/api/admin/overview"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=token("customer")).status_code == 403
    assert client.get(url, headers=token(hours=-1)).status_code == 401
    assert client.get(url, headers=token(secret="x" * 40)).status_code == 401


def test_overview_excludes_cancelled(client):
    data = get(client, "/overview").json()
    assert data["total_customers"] == 3
    assert (data["total_orders"], data["cancelled_orders"], data["total_revenue"]) == (2, 1, 150)
    assert (data["orders_today"], data["revenue_today"]) == (1, 100)
    assert get(client, "/top-products").json() == [{"name": "Milk", "quantity": 3, "revenue": 150}]


@pytest.mark.parametrize("period", ["daily", "weekly", "monthly"])
def test_reports(client, period):
    data = get(client, f"/reports?period={period}").json()
    assert data["totals"]["orders"] == sum(r["orders"] for r in data["rows"])
    assert data["rows"][-1]["revenue"] >= 100
    assert get(client, f"/reports/export?period={period}").text.startswith("period_start,orders")


def test_day_boundary_uses_india_time(client):
    assert service.to_local_date(datetime(2026, 1, 1, 19, 0)).isoformat() == "2026-01-02"


def test_bad_range(client):
    response = client.get("/api/admin/reports?from=2026-02-01&to=2026-01-01", headers=token())
    assert response.status_code == 400


def test_customers(client):
    for activity, name in [("active", "active"), ("inactive", "old"), ("no_orders", "none")]:
        data = get(client, f"/customers?activity={activity}").json()
        assert [c["name"] for c in data["items"]] == [name]
    assert get(client, "/customers?search=%25").json()["total"] == 0
    detail = get(client, "/customers/2").json()
    assert (detail["order_count"], detail["total_spent"], len(detail["recent_orders"])) == (1, 100, 2)
    assert client.get("/api/admin/customers/1", headers=token()).status_code == 404  # admins aren't customers


def test_dashboard(client):
    data = get(client, "/dashboard?days=90").json()
    assert len(data["series"]) == 90
    assert (data["current"]["revenue"], data["previous"]["revenue"]) == (150, 0)
    assert data["segments"] == {"active": 1, "inactive": 1, "no_orders": 1}
    assert data["recent_orders"][-1]["customer"] == "old"
    assert client.get("/api/admin/dashboard?days=5000", headers=token()).status_code == 422
