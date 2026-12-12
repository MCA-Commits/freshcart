from datetime import datetime, timedelta, timezone
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["JWT_SECRET"] = "test_jwt_secret_at_least_32_bytes_long!"
os.environ["FREE_DELIVERY_THRESHOLD"] = "500"
os.environ["STANDARD_DELIVERY_CHARGE"] = "40"

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Coupon, Product  # noqa: E402

SQLALCHEMY_TEST_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    future=True,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_customer_and_token(
    client: TestClient,
    email="buyer@freshcart.test",
    name="Test Buyer",
    phone="9876543210",
):
    res = client.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "phone": phone,
            "password": "FreshCart@123",
        },
    )
    assert res.status_code == 201
    data = res.json()
    return data["user"], data["token"]


def seed_catalog_and_coupons(db):
    mango = Product(
        name="Alphonso Mangoes",
        category="Fruits",
        price=200.0,
        image="/img/mango.png",
        unit="1 kg",
        stock=5,
        is_available=True,
    )
    milk = Product(
        name="Fresh Milk",
        price=60.0,
        image="/img/milk.png",
        unit="1 L",
        stock=10,
        is_available=True,
    )
    out_of_stock = Product(
        name="Imported Cherries",
        price=350.0,
        image="/img/cherries.png",
        unit="250 g",
        stock=0,
        is_available=True,
    )
    unavailable = Product(
        name="Seasonal Strawberries",
        price=150.0,
        image="/img/strawberry.png",
        unit="250 g",
        stock=10,
        is_available=False,
    )
    db.add_all([mango, milk, out_of_stock, unavailable])

    now = datetime.now(timezone.utc)
    db.add_all(
        [
            Coupon(
                code="FRESH10",
                description="10% off on orders >= 200",
                discount_type="percentage",
                discount_value=10.0,
                min_order_amount=200.0,
                max_discount_amount=100.0,
                expires_at=now + timedelta(days=7),
                is_active=True,
                per_user_limit=1,
            ),
            Coupon(
                code="FLAT50",
                description="Flat 50 off on orders >= 300",
                discount_type="flat",
                discount_value=50.0,
                min_order_amount=300.0,
                expires_at=now + timedelta(days=7),
                is_active=True,
                per_user_limit=1,
            ),
            Coupon(
                code="EXPIRED",
                description="Expired coupon",
                discount_type="flat",
                discount_value=50.0,
                min_order_amount=100.0,
                expires_at=now - timedelta(days=1),
                is_active=True,
            ),
        ]
    )
    db.commit()
    db.refresh(mango)
    db.refresh(milk)
    db.refresh(out_of_stock)
    db.refresh(unavailable)
    return {
        "mango": mango,
        "milk": milk,
        "out_of_stock": out_of_stock,
        "unavailable": unavailable,
    }


def test_add_product_and_prevent_duplicate_entries(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 2})
    assert first.status_code == 200
    assert len(first.json()["cart"]["items"]) == 1
    assert first.json()["cart"]["items"][0]["quantity"] == 2
    assert first.json()["cart"]["pricing"]["subtotal"] == 400.0

    second = client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 1})
    assert second.status_code == 200
    assert len(second.json()["cart"]["items"]) == 1
    assert second.json()["cart"]["items"][0]["quantity"] == 3
    assert second.json()["cart"]["pricing"]["subtotal"] == 600.0


def test_update_quantities_prevent_invalid_and_check_stock(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    headers = {"Authorization": f"Bearer {token}"}

    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 2})

    inc = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": 4})
    assert inc.status_code == 200
    assert inc.json()["cart"]["items"][0]["quantity"] == 4
    assert inc.json()["cart"]["pricing"]["subtotal"] == 800.0

    dec = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": 1})
    assert dec.status_code == 200
    assert dec.json()["cart"]["items"][0]["quantity"] == 1
    assert dec.json()["cart"]["pricing"]["subtotal"] == 200.0

    zero_qty = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": 0})
    assert zero_qty.status_code == 400

    neg_qty = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": -2})
    assert neg_qty.status_code == 400

    over_stock = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": 6})
    assert over_stock.status_code == 400


def test_remove_items_empty_cart_and_clear_cart(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    milk = products["milk"]
    headers = {"Authorization": f"Bearer {token}"}

    empty_res = client.get("/api/cart", headers=headers)
    assert empty_res.status_code == 200
    assert empty_res.json()["cart"]["items"] == []
    assert empty_res.json()["cart"]["pricing"]["total"] == 0.0

    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 1})
    client.post("/api/cart/items", headers=headers, json={"productId": milk.id, "quantity": 2})

    removed = client.delete(f"/api/cart/items/{mango.id}", headers=headers)
    assert removed.status_code == 200
    assert len(removed.json()["cart"]["items"]) == 1
    assert removed.json()["cart"]["pricing"]["subtotal"] == 120.0

    cleared = client.delete("/api/cart", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["cart"]["items"] == []
    assert cleared.json()["cart"]["pricing"]["subtotal"] == 0.0
    assert cleared.json()["cart"]["pricing"]["deliveryCharge"] == 0.0
    assert cleared.json()["cart"]["pricing"]["total"] == 0.0


def test_subtotal_delivery_valid_and_invalid_discounts_and_final_total(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    milk = products["milk"]
    headers = {"Authorization": f"Bearer {token}"}

    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 1})
    cart_res = client.post("/api/cart/items", headers=headers, json={"productId": milk.id, "quantity": 1})

    # 200 + 60 = 260 (< 500 threshold => delivery = 40, total = 300)
    assert cart_res.json()["cart"]["pricing"] == {
        "subtotal": 260.0,
        "deliveryCharge": 40.0,
        "discount": 0.0,
        "total": 300.0,
        "freeDeliveryThreshold": 500.0,
    }

    # Invalid: expired coupon
    expired_res = client.post("/api/cart/apply-coupon", headers=headers, json={"code": "EXPIRED"})
    assert expired_res.status_code == 400

    # Invalid: minimum subtotal not met (FLAT50 requires 300)
    min_order_res = client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FLAT50"})
    assert min_order_res.status_code == 400

    # Valid: FRESH10 => 10% of 260 = 26; total = 260 + 40 - 26 = 274
    valid_res = client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"})
    assert valid_res.status_code == 200
    assert valid_res.json()["cart"]["pricing"]["discount"] == 26.0
    assert valid_res.json()["cart"]["pricing"]["total"] == 274.0

    # Prevent repeated/stacked coupon application
    repeat_res = client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"})
    assert repeat_res.status_code == 400

    # Removing coupon restores final total
    rem_res = client.delete("/api/cart/remove-coupon", headers=headers)
    assert rem_res.status_code == 200
    assert rem_res.json()["cart"]["pricing"]["discount"] == 0.0
    assert rem_res.json()["cart"]["pricing"]["total"] == 300.0

    # Increasing subtotal >= 500 triggers free delivery
    free_del = client.patch(f"/api/cart/items/{mango.id}", headers=headers, json={"quantity": 3})
    assert free_del.json()["cart"]["pricing"]["subtotal"] == 660.0
    assert free_del.json()["cart"]["pricing"]["deliveryCharge"] == 0.0
    assert free_del.json()["cart"]["pricing"]["total"] == 660.0


def test_delivery_address_validation_and_customer_ownership(client, db_session):
    _, token_a = create_customer_and_token(client, email="a@freshcart.test", name="Buyer A")
    _, token_b = create_customer_and_token(client, email="b@freshcart.test", name="Buyer B")
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    bad_addr = client.post(
        "/api/addresses",
        headers=headers_a,
        json={
            "fullName": "",
            "phone": "9876543210",
            "street": "101 Park Street",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postalCode": "560001",
        },
    )
    assert bad_addr.status_code == 400

    good_addr = client.post(
        "/api/addresses",
        headers=headers_a,
        json={
            "label": "Home",
            "fullName": "Buyer A",
            "phone": "9876543210",
            "street": "101 Park Street",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postalCode": "560001",
        },
    )
    assert good_addr.status_code == 201
    addr_id = good_addr.json()["address"]["id"]

    # Buyer B cannot check out using Buyer A's address
    client.post("/api/cart/items", headers=headers_b, json={"productId": mango.id, "quantity": 1})
    cross_checkout = client.post(
        "/api/checkout/place-order",
        headers=headers_b,
        json={"addressId": addr_id, "paymentMethod": "COD"},
    )
    assert cross_checkout.status_code == 404


def test_prevent_empty_cart_and_out_of_stock_checkout(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    out_of_stock = products["out_of_stock"]
    unavailable = products["unavailable"]
    headers = {"Authorization": f"Bearer {token}"}

    addr_res = client.post(
        "/api/addresses",
        headers=headers,
        json={
            "fullName": "Test Buyer",
            "phone": "9876543210",
            "street": "10 Main Road",
            "city": "Chennai",
            "state": "Tamil Nadu",
            "postalCode": "600001",
        },
    )
    address_id = addr_res.json()["address"]["id"]

    # Empty cart checkout blocked
    empty_chk = client.post(
        "/api/checkout/place-order",
        headers=headers,
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert empty_chk.status_code == 400

    # Out of stock / unavailable rejected
    assert client.post("/api/cart/items", headers=headers, json={"productId": out_of_stock.id, "quantity": 1}).status_code == 400
    assert client.post("/api/cart/items", headers=headers, json={"productId": unavailable.id, "quantity": 1}).status_code == 400

    # Add 3 mangoes, then stock drops to 1 before checkout
    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 3})
    mango.stock = 1
    db_session.commit()

    stock_fail = client.post(
        "/api/checkout/place-order",
        headers=headers,
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert stock_fail.status_code == 409

    # Cart must remain intact after failed checkout
    cart_after = client.get("/api/cart", headers=headers)
    assert len(cart_after.json()["cart"]["items"]) == 1


def test_successful_checkout_idempotency_failures_and_cart_clearing(client, db_session):
    _, token = create_customer_and_token(client)
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    milk = products["milk"]
    headers = {"Authorization": f"Bearer {token}"}

    addr_res = client.post(
        "/api/addresses",
        headers=headers,
        json={
            "fullName": "Test Buyer",
            "phone": "9876543210",
            "street": "22 Residency Road",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postalCode": "560025",
        },
    )
    address_id = addr_res.json()["address"]["id"]

    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 2})  # 400
    client.post("/api/cart/items", headers=headers, json={"productId": milk.id, "quantity": 2})   # 120 => 520

    client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"})  # 10% => 52; delivery 0; total 468

    # Invalid UPI fails checkout without clearing cart
    bad_upi = client.post(
        "/api/checkout/place-order",
        headers=headers,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "bad_upi"},
    )
    assert bad_upi.status_code == 400

    # Successful checkout with Idempotency-Key
    idem_headers = {**headers, "Idempotency-Key": "order-attempt-123"}
    order_res = client.post(
        "/api/checkout/place-order",
        headers=idem_headers,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "buyer@upi"},
    )
    assert order_res.status_code == 201
    order_data = order_res.json()
    assert order_data["duplicate"] is False
    assert order_data["order"]["orderNumber"].startswith("FC-")
    assert order_data["order"]["pricing"] == {
        "subtotal": 520.0,
        "deliveryCharge": 0.0,
        "discount": 52.0,
        "total": 468.0,
        "couponCode": "FRESH10",
    }
    assert order_data["order"]["paymentDetails"] == {
        "upiId": "buyer@upi",
        "paymentStatus": "Demo Paid",
    }

    # Cart cleared after successful order
    cart_after = client.get("/api/cart", headers=headers)
    assert cart_after.json()["cart"]["items"] == []
    assert cart_after.json()["cart"]["appliedCoupon"] is None

    # Stock decremented
    db_session.refresh(mango)
    db_session.refresh(milk)
    assert mango.stock == 3
    assert milk.stock == 8

    # Duplicate request with same Idempotency-Key returns same order, no duplicate order created
    dup_res = client.post(
        "/api/checkout/place-order",
        headers=idem_headers,
        json={"addressId": address_id, "paymentMethod": "UPI", "upiId": "buyer@upi"},
    )
    assert dup_res.status_code == 200
    assert dup_res.json()["duplicate"] is True
    assert dup_res.json()["order"]["id"] == order_data["order"]["id"]

    orders_res = client.get("/api/orders", headers=headers)
    assert len(orders_res.json()["orders"]) == 1

    # Coupon cannot be reused by same customer on subsequent cart
    client.post("/api/cart/items", headers=headers, json={"productId": mango.id, "quantity": 1})
    reuse_res = client.post("/api/cart/apply-coupon", headers=headers, json={"code": "FRESH10"})
    assert reuse_res.status_code == 400


def test_cart_persistence_isolation_price_sync_and_coupon_revalidation(client, db_session):
    _, token_a = create_customer_and_token(client, email="persist_a@freshcart.test", name="User A")
    _, token_b = create_customer_and_token(client, email="persist_b@freshcart.test", name="User B")
    products = seed_catalog_and_coupons(db_session)
    mango = products["mango"]
    milk = products["milk"]

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A adds 2 mangoes (400) and applies FLAT50 (minOrderAmount=300)
    client.post("/api/cart/items", headers=headers_a, json={"productId": mango.id, "quantity": 2})
    apply_res = client.post("/api/cart/apply-coupon", headers=headers_a, json={"code": "FLAT50"})
    assert apply_res.status_code == 200
    assert apply_res.json()["cart"]["pricing"]["discount"] == 50.0

    # User B's cart remains completely isolated and empty
    cart_b = client.get("/api/cart", headers=headers_b)
    assert cart_b.json()["cart"]["items"] == []

    # Decreasing User A's quantity drops subtotal to 200 (< 300), automatically removing FLAT50
    dec_res = client.patch(f"/api/cart/items/{mango.id}", headers=headers_a, json={"quantity": 1})
    assert dec_res.status_code == 200
    assert dec_res.json()["cart"]["appliedCoupon"] is None
    assert dec_res.json()["cart"]["pricing"]["discount"] == 0.0
    assert "FLAT50" in (dec_res.json()["cart"]["couponNotice"] or "")

    # Live product price update is reflected on cart refresh and checkout
    mango.price = 250.0
    db_session.commit()

    refreshed = client.get("/api/cart", headers=headers_a)
    assert refreshed.json()["cart"]["items"][0]["price"] == 250.0
    assert refreshed.json()["cart"]["pricing"]["subtotal"] == 250.0

    # Multi-item stock failure rolls back earlier items' stock cleanly
    addr_res = client.post(
        "/api/addresses",
        headers=headers_a,
        json={
            "fullName": "User A",
            "phone": "9876543210",
            "street": "15 Church St",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postalCode": "560001",
        },
    )
    address_id = addr_res.json()["address"]["id"]

    client.post("/api/cart/items", headers=headers_a, json={"productId": milk.id, "quantity": 2})
    milk.stock = 1
    db_session.commit()

    fail_chk = client.post(
        "/api/checkout/place-order",
        headers=headers_a,
        json={"addressId": address_id, "paymentMethod": "COD"},
    )
    assert fail_chk.status_code == 409
    db_session.refresh(mango)
    db_session.refresh(milk)
    assert mango.stock == 5
    assert milk.stock == 1


def test_auth_and_products_branch_compatibility(client, db_session):
    # Auth branch: weak password rejected
    weak = client.post(
        "/api/auth/register",
        json={
            "name": "Aarav",
            "email": "aarav@freshcart.test",
            "phone": "9876543210",
            "password": "password123",
        },
    )
    assert weak.status_code == 400

    _, token = create_customer_and_token(
        client, email="aarav@freshcart.test", name="Aarav", phone="9876543210"
    )
    headers = {"Authorization": f"Bearer {token}"}

    # Auth branch: /api/users/me & /api/users/me/addresses with line1/line2/pincode
    me_res = client.get("/api/users/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["user"]["phone"] == "9876543210"

    addr1 = client.post(
        "/api/users/me/addresses",
        headers=headers,
        json={
            "label": "Home",
            "fullName": "Aarav",
            "phone": "9876543210",
            "line1": "42 MG Road",
            "line2": "Near Metro",
            "city": "Bengaluru",
            "state": "Karnataka",
            "pincode": "560038",
        },
    )
    assert addr1.status_code == 201
    assert addr1.json()["address"]["line1"] == "42 MG Road"
    assert addr1.json()["address"]["pincode"] == "560038"

    # Products branch: productName, search, category filter
    seed_catalog_and_coupons(db_session)
    list_res = client.get("/api/products?q=Mangoes&category=Fruits")
    assert list_res.status_code == 200
    assert len(list_res.json()["products"]) == 1
    assert list_res.json()["products"][0]["productName"] == "Alphonso Mangoes"

    # Auth branch: logout blacklists current JWT
    logout_res = client.post("/api/auth/logout", headers=headers)
    assert logout_res.status_code == 200
    after_logout = client.get("/api/cart", headers=headers)
    assert after_logout.status_code == 401
