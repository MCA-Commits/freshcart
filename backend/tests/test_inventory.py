import os
from datetime import date, timedelta

import mongomock
import pytest
from fastapi.testclient import TestClient

os.environ["JWT_SECRET"] = "test_jwt_secret_at_least_32_bytes_long!"

from app.middleware.auth import create_access_token, hash_password  # noqa: E402
from app.config import database as database_module  # noqa: E402
from app.config.database import (  # noqa: E402
    get_db,
    get_database,
    init_db,
    load_mock_snapshot,
    mongomock_snapshot_path,
)
from app.main import app  # noqa: E402
from app.seed import seed_database  # noqa: E402
from app.services.inventory_service import sync_catalogue_to_inventory  # noqa: E402


@pytest.fixture()
def inv_client():
    mongo_client = mongomock.MongoClient(tz_aware=True)
    db = mongo_client["freshcart_inv_test"]
    prev_overrides = dict(app.dependency_overrides)

    def _override():
        yield db

    app.dependency_overrides[get_db] = _override

    admin_id = db.users.insert_one({
        "name": "Inv Admin",
        "email": "invadmin@freshcart.local",
        "password_hash": hash_password("Admin@1234"),
        "role": "admin",
        "tokenVersion": 0,
    }).inserted_id
    cust_id = db.users.insert_one({
        "name": "Cust User",
        "email": "custinv@freshcart.local",
        "password_hash": hash_password("Password123!"),
        "role": "customer",
        "tokenVersion": 0,
    }).inserted_id
    admin_headers = {"Authorization": f"Bearer {create_access_token(admin_id, 'admin', 0)}"}
    customer_headers = {"Authorization": f"Bearer {create_access_token(cust_id, 'customer', 0)}"}

    with TestClient(app) as client:
        yield client, db, admin_headers, customer_headers

    app.dependency_overrides.clear()
    app.dependency_overrides.update(prev_overrides)
    mongo_client.close()


def test_inventory_product_category_and_stock_workflow(inv_client):
    client, db, admin_headers, customer_headers = inv_client

    assert client.get("/api/inventory/products").status_code == 401
    assert client.get("/api/inventory/products", headers=customer_headers).status_code == 403

    cat_res = client.post(
        "/api/inventory/categories",
        headers=admin_headers,
        json={"name": "Produce", "description": "Fresh fruits and veggies"},
    )
    assert cat_res.status_code == 201
    cat_id = cat_res.json()["id"]

    dup_cat = client.post(
        "/api/inventory/categories",
        headers=admin_headers,
        json={"name": "Produce", "description": "Duplicate"},
    )
    assert dup_cat.status_code == 409

    prod_res = client.post(
        "/api/inventory/products",
        headers=admin_headers,
        json={
            "sku": "fr-avo-01",
            "name": "Organic Avocados",
            "image_url": "https://example.com/avocados.jpg",
            "category_id": cat_id,
            "price": "199.00",
            "quantity": 6,
            "low_stock_threshold": 5,
            "expiry_date": (date.today() + timedelta(days=5)).isoformat(),
        },
    )
    assert prod_res.status_code == 201
    product = prod_res.json()
    assert product["sku"] == "FR-AVO-01"
    assert product["is_available"] is True
    assert product["image_url"] == "https://example.com/avocados.jpg"

    # Verify it synced to catalogue_products too
    synced = db.catalogue_products.find_one({"sku": "FR-AVO-01"})
    assert synced is not None
    assert synced["stock"] == 6
    assert synced["image"] == "https://example.com/avocados.jpg"

    updated = client.patch(
        f"/api/inventory/products/{product['id']}",
        headers=admin_headers,
        json={"image_url": "data:image/png;base64,AA=="},
    )
    assert updated.status_code == 200
    assert updated.json()["image_url"] == "data:image/png;base64,AA=="
    assert db.catalogue_products.find_one({"sku": "FR-AVO-01"})["image"] == "data:image/png;base64,AA=="

    # Direct quantity edit must be rejected (400/422)
    direct = client.patch(
        f"/api/inventory/products/{product['id']}",
        headers=admin_headers,
        json={"quantity": 50},
    )
    assert direct.status_code in (400, 422)

    # Reduce stock -> triggers low-stock alert and history entry
    adjusted = client.patch(
        f"/api/inventory/products/{product['id']}/stock",
        headers=admin_headers,
        json={"quantity_change": -3, "reason": "Manual audit"},
    )
    assert adjusted.status_code == 200
    assert adjusted.json()["quantity"] == 3
    assert db.catalogue_products.find_one({"sku": "FR-AVO-01"})["stock"] == 3

    negative = client.patch(
        f"/api/inventory/products/{product['id']}/stock",
        headers=admin_headers,
        json={"quantity_change": -10, "reason": "Impossible"},
    )
    assert negative.status_code == 409

    alerts = client.get("/api/inventory/stock/alerts", headers=admin_headers).json()
    assert len(alerts) == 1
    assert alerts[0]["sku"] == "FR-AVO-01"

    expiring = client.get("/api/inventory/expiry?days=10", headers=admin_headers).json()
    assert len(expiring) == 1

    history = client.get("/api/inventory/stock/history", headers=admin_headers).json()
    assert [row["quantity_change"] for row in history] == [-3, 6]

    # Deleting category with products is blocked
    del_cat = client.delete(f"/api/inventory/categories/{cat_id}", headers=admin_headers)
    assert del_cat.status_code == 409

    # Archive product removes it from active list and updates catalogue
    archived = client.delete(f"/api/inventory/products/{product['id']}", headers=admin_headers)
    assert archived.status_code == 204
    assert client.get("/api/inventory/products", headers=admin_headers).json() == []
    assert db.catalogue_products.find_one({"sku": "FR-AVO-01"})["isActive"] is False


def test_inventory_rejects_unsupported_product_image_scheme(inv_client):
    client, _db, admin_headers, _customer_headers = inv_client

    response = client.post(
        "/api/inventory/products",
        headers=admin_headers,
        json={
            "sku": "BAD-IMAGE",
            "name": "Invalid image",
            "price": "1.00",
            "image_url": "javascript:alert(1)",
        },
    )

    assert response.status_code == 400
    assert "HTTP(S) URL" in response.json()["message"]


def test_seed_database_includes_extended_inventory_categories(inv_client):
    _client, db, _admin_headers, _customer_headers = inv_client

    seed_database(db)

    category_names = {category["name"] for category in db.categories.find()}
    assert {
        "Frozen foods",
        "Meat & seafood",
        "Household",
        "Personal care",
        "Baby care",
        "Pet supplies",
    }.issubset(category_names)


def test_catalogue_sync_and_auth_profile_lifecycle(inv_client):
    client, db, admin_headers, _customer_headers = inv_client

    db.catalogue_products.insert_one({
        "sku": "VEG-TOM-01",
        "productName": "Tomatoes",
        "category": "Vegetables",
        "description": "Fresh tomatoes",
        "price": 40,
        "stock": 10,
        "lowStockThreshold": 4,
        "isActive": True,
    })
    sync_catalogue_to_inventory(db)
    inv_products = client.get("/api/inventory/products", headers=admin_headers).json()
    assert len(inv_products) == 1
    assert inv_products[0]["name"] == "Tomatoes"

    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Sara Khan",
            "phone": "9998745621",
            "email": "sara@example.com",
            "password": "Password123!",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["token"]
    assert reg.json()["user"]["phone"] == "9998745621"
    headers = {"Authorization": f"Bearer {token}"}

    upd = client.put("/api/users/me", json={"name": "Sara K", "phone": "9998745622"}, headers=headers)
    assert upd.status_code == 200
    assert upd.json()["user"]["name"] == "Sara K"

    chpwd = client.put(
        "/api/users/change-password",
        json={"currentPassword": "Password123!", "newPassword": "NewPassword123!"},
        headers=headers,
    )
    assert chpwd.status_code == 200
    new_token = chpwd.json()["token"]
    # Old token should now fail due to tokenVersion bump
    assert client.get("/api/auth/me", headers=headers).status_code == 401
    # New token works
    new_headers = {"Authorization": f"Bearer {new_token}"}
    assert client.get("/api/auth/me", headers=new_headers).status_code == 200

    # Logout blacklists new_token
    assert client.post("/api/auth/logout", headers=new_headers).status_code == 200
    assert client.get("/api/auth/me", headers=new_headers).status_code == 401


def test_mongomock_fallback_persists_inventory_mutations(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    snapshot_path = tmp_path / "freshcart.json"
    mongo_uri = "mongodb://127.0.0.1:27017/freshcart_snapshot_test"
    monkeypatch.setenv("MONGODB_FALLBACK", "mongomock")
    monkeypatch.setenv("MONGO_URI", mongo_uri)
    monkeypatch.setenv("MONGOMOCK_DATA_PATH", str(snapshot_path))

    original_client = database_module._client
    previous_overrides = dict(app.dependency_overrides)
    mock_client = None
    restored_client = None
    app.dependency_overrides.clear()
    database_module._client = None
    try:
        mock_client = database_module.get_mongo_client()
        load_mock_snapshot(get_database(), snapshot_path)
        init_db()
        snapshot_db = get_database()
        snap_admin_id = snapshot_db.users.insert_one({
            "name": "Snap Admin",
            "email": "snapadmin@freshcart.local",
            "password_hash": hash_password("Admin@1234"),
            "role": "admin",
            "tokenVersion": 0,
        }).inserted_id
        snap_headers = {"Authorization": f"Bearer {create_access_token(snap_admin_id, 'admin', 0)}"}

        with TestClient(app) as client:
            response = client.post(
                "/api/inventory/products",
                headers=snap_headers,
                json={
                    "sku": "PERSIST-001",
                    "name": "Persistent sample",
                    "price": "12.50",
                    "quantity": 7,
                    "image_url": "data:image/png;base64,AA==",
                },
            )

        assert response.status_code == 201
        assert snapshot_path.is_file()
        mock_client.close()

        restored_client = mongomock.MongoClient(mongo_uri, tz_aware=True)
        restored = restored_client.get_default_database()
        load_mock_snapshot(restored, snapshot_path)
        product = restored.products.find_one({"sku": "PERSIST-001"})
        assert product is not None
        assert product["image_url"] == "data:image/png;base64,AA=="
        assert restored.catalogue_products.find_one({"sku": "PERSIST-001"})["image"] == (
            "data:image/png;base64,AA=="
        )
    finally:
        if mock_client is not None:
            mock_client.close()
        if restored_client is not None:
            restored_client.close()
        database_module._client = original_client
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


def test_mongomock_snapshot_path_uses_default_when_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MONGOMOCK_DATA_PATH", "")

    assert mongomock_snapshot_path().name == "freshcart.json"
