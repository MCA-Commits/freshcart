from copy import deepcopy
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import mongomock
from bson import ObjectId
from fastapi.testclient import TestClient

from app.models.product_model import get_products_collection
from app.main import app
from app import product_seed
from app.services import inventory_stock


class InMemoryProducts:
    def __init__(self):
        self.documents = [
            {
                "_id": ObjectId(),
                "sku": "VEG-SPN-002",
                "productName": "Baby Spinach",
                "category": "Vegetables",
                "description": "Fresh spinach.",
                "price": 35,
                "stock": 4,
                "lowStockThreshold": 8,
                "isActive": True,
                "createdAt": datetime.now(timezone.utc),
            },
            {
                "_id": ObjectId(),
                "sku": "FRU-APL-001",
                "productName": "Honeycrisp Apples",
                "category": "Fruits",
                "description": "Crisp apples.",
                "price": 349,
                "stock": 18,
                "lowStockThreshold": 6,
                "isActive": True,
                "createdAt": datetime.now(timezone.utc) - timedelta(days=1),
            },
        ]

    def find(self, _query):
        return deepcopy(self.documents)

    def find_one(self, query):
        return next(
            (
                deepcopy(document)
                for document in self.documents
                if document["_id"] == query.get("_id")
            ),
            None,
        )

    def insert_one(self, document):
        saved = deepcopy(document)
        saved["_id"] = ObjectId()
        self.documents.append(saved)
        return SimpleNamespace(inserted_id=saved["_id"])

    def update_one(self, query, update):
        for document in self.documents:
            if document["_id"] == query.get("_id"):
                document.update(update["$set"])
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def delete_one(self, query):
        for index, document in enumerate(self.documents):
            if document["_id"] == query.get("_id"):
                del self.documents[index]
                return SimpleNamespace(deleted_count=1)
        return SimpleNamespace(deleted_count=0)


def client_with_products(monkeypatch):
    collection = InMemoryProducts()
    monkeypatch.delenv("INVENTORY_API_URL", raising=False)
    app.dependency_overrides[get_products_collection] = lambda: collection
    return TestClient(app), collection


def test_list_search_and_filters_use_catalogue_inventory_fields(monkeypatch):
    client, _collection = client_with_products(monkeypatch)
    try:
        response = client.get(
            "/api/catalogue/products",
            params={
                "q": "spinach",
                "category": "Vegetables",
                "minPrice": 20,
                "maxPrice": 50,
                "availability": "available",
            },
        )

        assert response.status_code == 200
        products = response.json()
        assert len(products) == 1
        assert products[0]["productName"] == "Baby Spinach"
        assert products[0]["stock"] == 4
        assert products[0]["isAvailable"] is True
    finally:
        app.dependency_overrides.pop(get_products_collection, None)
        client.close()


def test_create_update_and_delete_product(monkeypatch):
    client, _collection = client_with_products(monkeypatch)
    try:
        created = client.post(
            "/api/catalogue/products",
            json={
                "sku": "FC-BAK-BREAD-001",
                "productName": "Fresh Bread",
                "category": "Bakery",
                "description": "Baked today.",
                "price": 80,
                "stock": 5,
                "unit": "400 g loaf",
                "image": "",
            },
        )
        assert created.status_code == 201
        assert created.json()["unit"] == "400 g loaf"
        product_id = created.json()["_id"]

        updated = client.put(
            f"/api/catalogue/products/{product_id}",
            json={"stock": 0},
        )
        assert updated.status_code == 200
        assert updated.json()["isAvailable"] is False

        deleted = client.delete(f"/api/catalogue/products/{product_id}")
        assert deleted.status_code == 200
        assert deleted.json()["message"] == "Product deleted successfully."
    finally:
        app.dependency_overrides.pop(get_products_collection, None)
        client.close()


def test_sample_seed_migrates_demo_products_once_and_keeps_custom_products(monkeypatch):
    database = mongomock.MongoClient().freshcart
    collection = database.catalogue_products
    collection.insert_many(
        [
            {"sku": "FRU-APL-001", "productName": "Honeycrisp Apples", "price": 349},
            {"sku": "CUSTOM-001", "productName": "Custom Grocery", "price": 50},
        ]
    )
    monkeypatch.setattr(product_seed, "get_products_collection", lambda: collection)

    product_seed.ensure_sample_products()

    migrated = collection.find_one({"sku": "FRU-APL-001"})
    assert migrated["productName"] == "Kashmiri Apples"
    assert migrated["price"] == 220
    assert collection.find_one({"sku": "FC-BAK-RAGI-003"})["productName"] == "Ragi Cookies"
    assert collection.find_one({"sku": "CUSTOM-001"})["productName"] == "Custom Grocery"
<<<<<<< HEAD
    assert collection.count_documents({}) == 37
=======
    assert collection.count_documents({}) == 19
>>>>>>> e8e8e7f30816c877fa050f337f425db4deb1435e

    collection.update_one({"sku": "FRU-APL-001"}, {"$set": {"price": 250}})
    product_seed.ensure_sample_products()
    assert collection.find_one({"sku": "FRU-APL-001"})["price"] == 250


def test_invalid_product_id_and_invalid_payload_return_client_errors(monkeypatch):
    client, _collection = client_with_products(monkeypatch)
    try:
        invalid_id = client.get("/api/catalogue/products/not-an-object-id")
        invalid_price = client.post(
            "/api/catalogue/products",
            json={
                "productName": "Invalid",
                "category": "Fruits",
                "description": "Invalid price.",
                "price": -1,
                "stock": 1,
            },
        )

        assert invalid_id.status_code == 400
        assert invalid_price.status_code == 400
    finally:
        app.dependency_overrides.pop(get_products_collection, None)
        client.close()


def test_inventory_stock_is_matched_by_sku(monkeypatch):
    monkeypatch.setattr(
        inventory_stock,
        "_fetch_inventory_by_sku",
        lambda: {
            "VEG-SPN-002": {
                "quantity": 13,
                "low_stock_threshold": 6,
                "expiry_date": "2027-01-15",
                "is_active": True,
            }
        },
    )
    product = {"sku": "veg-spn-002", "stock": 4, "lowStockThreshold": 8}

    [enriched] = inventory_stock.apply_inventory_stock([product])

    assert enriched["stock"] == 13
    assert enriched["lowStockThreshold"] == 6
    assert enriched["expiryDate"] == "2027-01-15"
    assert enriched["isActive"] is True
    assert product["stock"] == 4


def test_inventory_service_uses_sku_product_endpoint(monkeypatch):
    calls = []

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return [
                {
                    "sku": "VEG-SPN-002",
                    "quantity": 13,
                    "low_stock_threshold": 6,
                    "expiry_date": "2027-01-15",
                    "is_active": True,
                }
            ]

    class FakeClient:
        def __enter__(self):
            return self

        def __exit__(self, _type, _value, _traceback):
            return False

        def get(self, url, params):
            calls.append((url, params))
            return FakeResponse()

    monkeypatch.setenv("INVENTORY_API_URL", "http://inventory.test/api/inventory/")
    monkeypatch.setattr(inventory_stock.httpx, "Client", lambda **_kwargs: FakeClient())

    stock = inventory_stock._fetch_inventory_by_sku()

    assert calls[0][0] == "http://inventory.test/api/inventory/products"
    assert calls[0][1]["include_archived"] == "true"
    assert stock["VEG-SPN-002"]["quantity"] == 13


def test_existing_home_products_api_is_not_replaced():
    with TestClient(app) as client:
        response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json().keys() == {"success", "products"}
