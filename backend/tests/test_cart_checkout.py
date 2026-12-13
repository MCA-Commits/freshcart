from datetime import datetime, timedelta, timezone
import os

import mongomock
import pytest
from fastapi.testclient import TestClient

os.environ["JWT_SECRET"] = "test_jwt_secret_at_least_32_bytes_long!"
os.environ["FREE_DELIVERY_THRESHOLD"] = "500"
os.environ["STANDARD_DELIVERY_CHARGE"] = "40"

from app.config.database import get_db  # noqa: E402
from app.main import app  # noqa: E402

mongo_client = mongomock.MongoClient(tz_aware=True)
test_db = mongo_client["freshcart_test"]


def override_get_db():
    yield test_db


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_database():
    mongo_client.drop_database("freshcart_test")
    yield


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def create_customer_and_token(
    client: TestClient, email="buyer@freshcart.test", name="Test Buyer"
):
    response = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "Password123!"},
    )
    assert response.status_code == 201
    data = response.json()
    return data["user"], data["token"]


def seed_catalog_and_coupons(db=test_db):
    products = {
        "mango": {
            "name": "Alphonso Mangoes",
            "price": 200.0,
            "image": "/img/mango.png",
            "unit": "1 kg",
            "stock": 5,
            "isAvailable": True,
            "category": "Fruits",
            "description": "",
        },
        "milk": {
            "name": "Fresh Milk",
            "price": 60.0,
            "image": "/img/milk.png",
            "unit": "1 L",
            "stock": 10,
            "isAvailable": True,
            "category": "Dairy",
            "description": "",
        },
        "out_of_stock": {
            "name": "Imported Cherries",
            "price": 350.0,
            "image": "/img/cherries.png",
            "unit": "250 g",
            "stock": 0,
            "isAvailable": True,
            "category": "Fruits",
            "description": "",
        },
        "unavailable": {
            "name": "Seasonal Strawberries",
            "price": 150.0,
            "image": "/img/strawberry.png",
            "unit": "250 g",
            "stock": 10,
            "isAvailable": False,
            "category": "Fruits",
            "description": "",
        },
    }
    for product in products.values():
        product["_id"] = db.products.insert_one(product).inserted_id

    now = datetime.now(timezone.utc)
    coupons = [
        {
            "code": "FRESH10",
            "description": "10% off on orders >= 200",
            "discountType": "percentage",
            "discountValue": 10.0,
            "minOrderAmount": 200.0,
            "maxDiscountAmount": 100.0,
            "expiresAt": now + timedelta(days=7),
            "isActive": True,
            "usedCount": 0,
            "perUserLimit": 1,
        },
        {
            "code": "FLAT50",
            "description": "Flat 50 off on orders >= 300",
            "discountType": "flat",
            "discountValue": 50.0,
            "minOrderAmount": 300.0,
            "expiresAt": now + timedelta(days=7),
            "isActive": True,
            "usedCount": 0,
            "perUserLimit": 1,
        },
        {
            "code": "EXPIRED",
            "description": "Expired coupon",
            "discountType": "flat",
            "discountValue": 50.0,
            "minOrderAmount": 100.0,
            "expiresAt": now - timedelta(days=1),
            "isActive": True,
            "usedCount": 0,
            "perUserLimit": 1,
        },
    ]
    db.coupons.insert_many(coupons)
    return products


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def create_address(client, headers, name="Test Buyer"):
    response = client.post(
        "/api/addresses",
        headers=headers,
        json={
            "fullName": name,
            "phone": "9876543210",
            "street": "10 Main Road",
            "city": "Chennai",
            "state": "Tamil Nadu",
            "postalCode": "600001",
        },
    )
    assert response.status_code == 201
    return response.json()["address"]["id"]


def test_add_product_and_prevent_duplicate_entries(client):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons()
    mango_id = str(products["mango"]["_id"])

    first = client.post(
        "/api/cart/items", headers=auth(token),
        json={"productId": mango_id, "quantity": 2},
    )
    assert first.status_code == 200
    assert len(first.json()["cart"]["items"]) == 1
    assert first.json()["cart"]["items"][0]["quantity"] == 2
    assert first.json()["cart"]["pricing"]["subtotal"] == 400.0

    second = client.post(
        "/api/cart/items", headers=auth(token),
        json={"productId": mango_id, "quantity": 1},
    )
    assert second.status_code == 200
    assert len(second.json()["cart"]["items"]) == 1
    assert second.json()["cart"]["items"][0]["quantity"] == 3
    assert second.json()["cart"]["pricing"]["subtotal"] == 600.0


def test_update_quantities_prevent_invalid_and_check_stock(client):
    _, token = create_customer_and_token(client)
    mango_id = str(seed_catalog_and_coupons()["mango"]["_id"])
    headers = auth(token)
    client.post("/api/cart/items", headers=headers, json={"productId": mango_id, "quantity": 2})

    increase = client.patch(
        f"/api/cart/items/{mango_id}", headers=headers, json={"quantity": 4}
    )
    assert increase.status_code == 200
    assert increase.json()["cart"]["items"][0]["quantity"] == 4
    assert increase.json()["cart"]["pricing"]["subtotal"] == 800.0

    decrease = client.patch(
        f"/api/cart/items/{mango_id}", headers=headers, json={"quantity": 1}
    )
    assert decrease.status_code == 200
    assert decrease.json()["cart"]["items"][0]["quantity"] == 1
    assert decrease.json()["cart"]["pricing"]["subtotal"] == 200.0

    for quantity in (0, -2, 6):
        response = client.patch(
            f"/api/cart/items/{mango_id}", headers=headers, json={"quantity": quantity}
        )
        assert response.status_code == 400


def test_remove_items_empty_cart_and_clear_cart(client):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons()
    headers = auth(token)
    mango_id = str(products["mango"]["_id"])
    milk_id = str(products["milk"]["_id"])

    empty = client.get("/api/cart", headers=headers)
    assert empty.status_code == 200
    assert empty.json()["cart"]["items"] == []
    assert empty.json()["cart"]["pricing"]["total"] == 0.0

    client.post("/api/cart/items", headers=headers, json={"productId": mango_id})
    client.post("/api/cart/items", headers=headers, json={"productId": milk_id, "quantity": 2})
    removed = client.delete(f"/api/cart/items/{mango_id}", headers=headers)
    assert removed.status_code == 200
    assert len(removed.json()["cart"]["items"]) == 1
    assert removed.json()["cart"]["pricing"]["subtotal"] == 120.0

    cleared = client.delete("/api/cart", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["cart"]["items"] == []
    assert cleared.json()["cart"]["pricing"] == {
        "subtotal": 0.0,
        "deliveryCharge": 0.0,
        "discount": 0.0,
        "total": 0.0,
        "freeDeliveryThreshold": 500.0,
    }


def test_coupon_rules_delivery_pricing_and_search(client):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons()
    headers = auth(token)
    mango_id = str(products["mango"]["_id"])
    milk_id = str(products["milk"]["_id"])
    client.post("/api/cart/items", headers=headers, json={"productId": mango_id})
    cart_response = client.post(
        "/api/cart/items", headers=headers,
        json={"productId": milk_id, "quantity": 1},
    )
    assert cart_response.json()["cart"]["pricing"] == {
        "subtotal": 260.0,
        "deliveryCharge": 40.0,
        "discount": 0.0,
        "total": 300.0,
        "freeDeliveryThreshold": 500.0,
    }

    for code in ("EXPIRED", "FLAT50"):
        response = client.post(
            "/api/cart/apply-coupon", headers=headers, json={"code": code}
        )
        assert response.status_code == 400
    applied = client.post(
        "/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"}
    )
    assert applied.status_code == 200
    assert applied.json()["cart"]["pricing"]["discount"] == 26.0
    assert applied.json()["cart"]["pricing"]["total"] == 274.0

    repeated = client.post(
        "/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"}
    )
    assert repeated.status_code == 400
    client.delete("/api/cart/remove-coupon", headers=headers)

    free_delivery = client.patch(
        f"/api/cart/items/{mango_id}", headers=headers, json={"quantity": 3}
    )
    assert free_delivery.json()["cart"]["pricing"]["subtotal"] == 660.0
    assert free_delivery.json()["cart"]["pricing"]["deliveryCharge"] == 0.0

    search = client.get("/api/products?q=mango&category=Fruits")
    assert search.status_code == 200
    assert [product["id"] for product in search.json()["products"]] == [mango_id]


def test_address_validation_ownership_and_empty_checkout(client):
    _, token_a = create_customer_and_token(client, "a@freshcart.test", "Buyer A")
    _, token_b = create_customer_and_token(client, "b@freshcart.test", "Buyer B")
    products = seed_catalog_and_coupons()
    bad_address = client.post(
        "/api/addresses", headers=auth(token_a),
        json={
            "fullName": "",
            "phone": "9876543210",
            "street": "101 Park Street",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postalCode": "560001",
        },
    )
    assert bad_address.status_code == 400

    address_id = create_address(client, auth(token_a), "Buyer A")
    client.post(
        "/api/cart/items", headers=auth(token_b),
        json={"productId": str(products["mango"]["_id"])},
    )
    cross_user = client.post(
        "/api/checkout/place-order", headers=auth(token_b),
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert cross_user.status_code == 404

    empty_cart = client.post(
        "/api/checkout/place-order", headers=auth(token_a),
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert empty_cart.status_code == 400


def test_stock_validation_preserves_cart(client):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons()
    headers = auth(token)
    mango_id = str(products["mango"]["_id"])
    address_id = create_address(client, headers)
    for key in ("out_of_stock", "unavailable"):
        response = client.post(
            "/api/cart/items", headers=headers,
            json={"productId": str(products[key]["_id"])},
        )
        assert response.status_code == 400

    client.post("/api/cart/items", headers=headers, json={"productId": mango_id, "quantity": 3})
    test_db.products.update_one(
        {"_id": products["mango"]["_id"]}, {"$set": {"stock": 1}}
    )
    response = client.post(
        "/api/checkout/place-order", headers=headers,
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert response.status_code == 409
    cart = client.get("/api/cart", headers=headers).json()["cart"]
    assert len(cart["items"]) == 1


def test_checkout_idempotency_orders_and_coupon_reuse(client):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons()
    headers = auth(token)
    mango_id = str(products["mango"]["_id"])
    milk_id = str(products["milk"]["_id"])
    address_id = create_address(client, headers)

    client.post("/api/cart/items", headers=headers, json={"productId": mango_id, "quantity": 2})
    client.post("/api/cart/items", headers=headers, json={"productId": milk_id, "quantity": 2})
    client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"})

    invalid_payment = client.post(
        "/api/checkout/place-order", headers=headers,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "bad_upi"},
    )
    assert invalid_payment.status_code == 400

    headers_with_key = {**headers, "Idempotency-Key": "order-attempt-123"}
    response = client.post(
        "/api/checkout/place-order", headers=headers_with_key,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "buyer@upi"},
    )
    assert response.status_code == 201
    order = response.json()["order"]
    assert order["orderNumber"].startswith("FC-")
    assert order["pricing"] == {
        "subtotal": 520.0,
        "deliveryCharge": 0.0,
        "discount": 52.0,
        "total": 468.0,
        "couponCode": "FRESH10",
    }
    assert order["paymentDetails"] == {
        "upiId": "buyer@upi",
        "paymentStatus": "Demo Paid",
    }
    assert client.get("/api/cart", headers=headers).json()["cart"]["items"] == []
    assert test_db.products.find_one({"_id": products["mango"]["_id"]})["stock"] == 3
    assert test_db.products.find_one({"_id": products["milk"]["_id"]})["stock"] == 8

    duplicate = client.post(
        "/api/checkout/place-order", headers=headers_with_key,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "buyer@upi"},
    )
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert duplicate.json()["order"]["id"] == order["id"]

    listing = client.get("/api/orders/my-orders", headers=headers)
    assert len(listing.json()["orders"]) == 1
    assert listing.json()["orders"][0]["orderStatus"] == "Pending"
    details = client.get(f"/api/orders/{order['id']}", headers=headers)
    assert details.status_code == 200
    tracking = client.get(f"/api/orders/{order['id']}/track", headers=headers)
    assert tracking.json()["currentStatus"] == "Pending"

    client.post("/api/cart/items", headers=headers, json={"productId": mango_id})
    reused_coupon = client.post(
        "/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"}
    )
    assert reused_coupon.status_code == 400


def test_cart_isolation_live_price_coupon_revalidation_and_order_cancel(client):
    _, token_a = create_customer_and_token(client, "persist_a@freshcart.test", "User A")
    _, token_b = create_customer_and_token(client, "persist_b@freshcart.test", "User B")
    products = seed_catalog_and_coupons()
    headers_a = auth(token_a)
    headers_b = auth(token_b)
    mango_id = str(products["mango"]["_id"])

    client.post("/api/cart/items", headers=headers_a, json={"productId": mango_id, "quantity": 2})
    assert client.post(
        "/api/cart/apply-coupon", headers=headers_a, json={"code": "FLAT50"}
    ).status_code == 200
    assert client.get("/api/cart", headers=headers_b).json()["cart"]["items"] == []

    decrease = client.patch(
        f"/api/cart/items/{mango_id}", headers=headers_a, json={"quantity": 1}
    )
    assert decrease.json()["cart"]["appliedCoupon"] is None
    assert "FLAT50" in decrease.json()["cart"]["couponNotice"]

    test_db.products.update_one(
        {"_id": products["mango"]["_id"]}, {"$set": {"price": 250.0}}
    )
    refreshed = client.get("/api/cart", headers=headers_a).json()["cart"]
    assert refreshed["items"][0]["price"] == 250.0
    assert refreshed["pricing"]["subtotal"] == 250.0

    address_id = create_address(client, headers_a, "User A")
    client.post("/api/cart/items", headers=headers_a, json={"productId": mango_id})
    order_response = client.post(
        "/api/checkout/place-order", headers=headers_a,
        json={
            "addressId": address_id,
            "paymentMethod": "COD",
            "idempotencyKey": "cancel-order-key",
        },
    )
    assert order_response.status_code == 201
    order_id = order_response.json()["order"]["id"]
    cancellation = client.patch(
        f"/api/orders/{order_id}/cancel",
        headers=headers_a,
        json={"reason": "Changed my mind"},
    )
    assert cancellation.status_code == 200
    assert cancellation.json()["orderStatus"] == "Cancelled"
    assert test_db.products.find_one({"_id": products["mango"]["_id"]})["stock"] == 5


def test_catalogue_products_checkout_and_cancel_stock_sync(client):
    _, token = create_customer_and_token(client, "cat@freshcart.test", "Catalogue Buyer")
    headers = auth(token)

    cat_prod = {
        "sku": "FC-CAT-001",
        "productName": "Kashmiri Apples",
        "category": "Fruits",
        "description": "Crisp Kashmiri apples.",
        "price": 220.0,
        "stock": 6,
        "unit": "1 kg",
        "image": "/img/apples.png",
        "isActive": True,
    }
    cat_oid = test_db.catalogue_products.insert_one(cat_prod).inserted_id
    cat_id = str(cat_oid)

    added = client.post(
        "/api/cart/items",
        headers=headers,
        json={"productId": cat_id, "quantity": 2},
    )
    assert added.status_code == 200
    assert added.json()["cart"]["items"][0]["name"] == "Kashmiri Apples"
    assert added.json()["cart"]["pricing"]["subtotal"] == 440.0

    address_id = create_address(client, headers, "Catalogue Buyer")
    order_res = client.post(
        "/api/checkout/place-order",
        headers=headers,
        json={
            "addressId": address_id,
            "paymentMethod": "COD",
            "idempotencyKey": "cat-order-1",
        },
    )
    assert order_res.status_code == 201
    assert test_db.catalogue_products.find_one({"_id": cat_oid})["stock"] == 4

    order_id = order_res.json()["order"]["id"]
    cancel_res = client.patch(
        f"/api/orders/{order_id}/cancel",
        headers=headers,
        json={"reason": "Testing stock restore"},
    )
    assert cancel_res.status_code == 200
    assert test_db.catalogue_products.find_one({"_id": cat_oid})["stock"] == 6


def test_email_password_and_expired_archived_product_edge_cases(client):
    for bad_email in ("invalid", "sara@", "sara@domain", "a..b@gmail.com", ".sara@gmail.com", "a b@gmail.com"):
        reg = client.post(
            "/api/auth/register",
            json={"name": "Sara", "email": bad_email, "password": "Password123!"},
        )
        assert reg.status_code == 400
        log = client.post(
            "/api/auth/login",
            json={"email": bad_email, "password": "Password123!"},
        )
        assert log.status_code == 400

    for weak_pw in ("password123", "abcdefgh", "ALLUPPER1", "NoDigitsOrSym"):
        reg = client.post(
            "/api/auth/register",
            json={"name": "Sara", "email": "sara@gmail.com", "password": weak_pw},
        )
        assert reg.status_code == 400

    short_name = client.post(
        "/api/auth/register",
        json={"name": "S", "email": "sara@gmail.com", "password": "Password123!"},
    )
    assert short_name.status_code == 400

    _, token = create_customer_and_token(client, "edge@freshcart.test", "Edge User")
    headers = auth(token)

    expired_id = str(
        test_db.catalogue_products.insert_one(
            {
                "productName": "Expired Curd",
                "category": "Dairy",
                "price": 45.0,
                "stock": 10,
                "expiryDate": datetime.now(timezone.utc) - timedelta(days=2),
                "isActive": True,
            }
        ).inserted_id
    )
    archived_id = str(
        test_db.catalogue_products.insert_one(
            {
                "productName": "Archived Tea",
                "category": "Beverages",
                "price": 120.0,
                "stock": 10,
                "isActive": False,
            }
        ).inserted_id
    )
    fresh_oid = test_db.catalogue_products.insert_one(
        {
            "productName": "Fresh Paneer",
            "category": "Dairy",
            "price": 90.0,
            "stock": 5,
            "expiryDate": datetime.now(timezone.utc) + timedelta(days=5),
            "isActive": True,
        }
    ).inserted_id
    fresh_id = str(fresh_oid)

    assert client.post("/api/cart/items", headers=headers, json={"productId": expired_id}).status_code == 400
    assert client.post("/api/cart/items", headers=headers, json={"productId": archived_id}).status_code == 400
    assert client.post("/api/cart/items", headers=headers, json={"productId": fresh_id, "quantity": 0}).status_code == 400

    # Add fresh product, then it expires before checkout -> blocked cleanly
    assert client.post("/api/cart/items", headers=headers, json={"productId": fresh_id, "quantity": 1}).status_code == 200
    test_db.catalogue_products.update_one(
        {"_id": fresh_oid},
        {"$set": {"expiryDate": datetime.now(timezone.utc) - timedelta(days=1)}},
    )
    cart_check = client.get("/api/cart", headers=headers).json()["cart"]
    assert cart_check["hasStockIssues"] is True
    assert "expired" in cart_check["items"][0]["stockIssue"].lower()

    address_id = create_address(client, headers, "Edge User")
    chk = client.post(
        "/api/checkout/place-order",
        headers=headers,
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert chk.status_code == 409

