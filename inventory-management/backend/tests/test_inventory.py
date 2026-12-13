from collections.abc import Iterator

import mongomock
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.seed import seed_sample_data


@pytest.fixture
def client() -> Iterator[TestClient]:
    mongo_client = mongomock.MongoClient()
    database = mongo_client.get_database("freshcart_test")
    application = create_app(database, seed_samples=False)
    with TestClient(application) as test_client:
        yield test_client
    mongo_client.close()


def test_sample_inventory_is_seeded_once_for_an_empty_database(client: TestClient) -> None:
    database = client.app.state.database
    assert seed_sample_data(database) is True
    assert seed_sample_data(database) is False

    products = client.get("/api/inventory/products").json()
    categories = client.get("/api/inventory/categories").json()
    movements = client.get("/api/inventory/stock/history").json()

    assert len(products) == 5
    assert len(categories) == 4
    assert len(movements) == 4
    assert {product["name"] for product in products} >= {"Baby Spinach", "Whole Milk"}


def test_app_startup_seeds_sample_products_by_default() -> None:
    mongo_client = mongomock.MongoClient()
    database = mongo_client.get_database("freshcart_seed_test")
    application = create_app(database)
    with TestClient(application) as test_client:
        products = test_client.get("/api/inventory/products").json()
        assert len(products) == 5
        assert any(product["name"] == "Jasmine Rice" for product in products)
    mongo_client.close()


def test_product_stock_adjustment_is_recorded_and_cannot_go_negative(
    client: TestClient,
) -> None:
    created = client.post(
        "/api/inventory/products",
        json={
            "sku": "ap-001",
            "name": "Apples",
            "price": "2.50",
            "quantity": 8,
            "low_stock_threshold": 3,
        },
    )
    assert created.status_code == 201
    product = created.json()
    assert product["sku"] == "AP-001"
    assert product["is_available"] is True
    assert len(product["id"]) == 24

    duplicate = client.post(
        "/api/inventory/products",
        json={
            "sku": "AP-001",
            "name": "Duplicate apples",
            "price": "2.50",
        },
    )
    assert duplicate.status_code == 409

    direct_quantity_edit = client.patch(
        f"/api/inventory/products/{product['id']}",
        json={"quantity": 100},
    )
    assert direct_quantity_edit.status_code == 422

    adjusted = client.patch(
        f"/api/inventory/products/{product['id']}/stock",
        json={"quantity_change": -5, "reason": "Damaged stock"},
    )
    assert adjusted.status_code == 200
    assert adjusted.json()["quantity"] == 3

    rejected = client.patch(
        f"/api/inventory/products/{product['id']}/stock",
        json={"quantity_change": -4, "reason": "Invalid reduction"},
    )
    assert rejected.status_code == 409

    history = client.get("/api/inventory/stock/history")
    assert history.status_code == 200
    assert [row["quantity_change"] for row in history.json()] == [-5, 8]


def test_inventory_mutations_are_available_without_authentication(client: TestClient) -> None:
    response = client.post(
        "/api/inventory/categories",
        json={"name": "Produce", "description": ""},
    )
    assert response.status_code == 201


def test_category_cannot_be_deleted_while_products_use_it(
    client: TestClient,
) -> None:
    category_response = client.post(
        "/api/inventory/categories",
        json={"name": "Produce", "description": ""},
    )
    assert category_response.status_code == 201
    category_id = category_response.json()["id"]

    product_response = client.post(
        "/api/inventory/products",
        json={
            "sku": "BAN-001",
            "name": "Bananas",
            "price": "1.25",
            "category_id": category_id,
        },
    )
    assert product_response.status_code == 201

    deletion = client.delete(f"/api/inventory/categories/{category_id}")
    assert deletion.status_code == 409


def test_archiving_product_keeps_stock_history(
    client: TestClient,
) -> None:
    product_response = client.post(
        "/api/inventory/products",
        json={
            "sku": "MILK-01",
            "name": "Milk",
            "price": "3.00",
            "quantity": 4,
        },
    )
    product_id = product_response.json()["id"]

    archived = client.delete(f"/api/inventory/products/{product_id}")
    assert archived.status_code == 204
    assert client.get("/api/inventory/products?include_archived=true").json()[0]["is_active"] is False
    assert len(client.get("/api/inventory/stock/history").json()) == 1
