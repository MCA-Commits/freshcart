from datetime import datetime, timedelta, timezone
from .auth import hash_password
from .database import SessionLocal, init_db
from .models import Address, Coupon, Product, User


def seed_database():
    init_db()
    db = SessionLocal()
    try:
        customer = db.query(User).filter(User.email == "customer@freshcart.local").first()
        if not customer:
            customer = User(
                name="Aarav Sharma",
                email="customer@freshcart.local",
                password_hash=hash_password("Password123!"),
                role="customer",
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)

        if db.query(Product).count() == 0:
            db.add_all(
                [
                    Product(
                        name="Organic Alphonso Mangoes",
                        description="Fresh handpicked Ratnagiri Alphonso mangoes.",
                        price=240.0,
                        image="https://placehold.co/300x220?text=Mangoes",
                        category="Fruits",
                        unit="1 kg",
                        stock=15,
                        is_available=True,
                    ),
                    Product(
                        name="Farm Fresh Whole Milk",
                        description="Pasteurized A2 cow milk.",
                        price=68.0,
                        image="https://placehold.co/300x220?text=Fresh+Milk",
                        category="Dairy",
                        unit="1 L",
                        stock=25,
                        is_available=True,
                    ),
                    Product(
                        name="Whole Wheat Sourdough Bread",
                        description="Artisan slow-fermented whole wheat loaf.",
                        price=95.0,
                        image="https://placehold.co/300x220?text=Bread",
                        category="Bakery",
                        unit="400 g",
                        stock=12,
                        is_available=True,
                    ),
                    Product(
                        name="Basmati Aged Rice",
                        description="Extra-long grain aromatic basmati rice.",
                        price=320.0,
                        image="https://placehold.co/300x220?text=Basmati+Rice",
                        category="Staples",
                        unit="2 kg",
                        stock=8,
                        is_available=True,
                    ),
                    Product(
                        name="Hass Avocados",
                        description="Imported avocados (out of stock sample).",
                        price=180.0,
                        image="https://placehold.co/300x220?text=Avocados",
                        category="Fruits",
                        unit="2 pcs",
                        stock=0,
                        is_available=True,
                    ),
                ]
            )
            db.commit()

        if db.query(Address).filter(Address.user_id == customer.id).count() == 0:
            db.add_all(
                [
                    Address(
                        user_id=customer.id,
                        label="Home",
                        full_name="Aarav Sharma",
                        phone="9876543210",
                        street="42 MG Road, Indiranagar",
                        landmark="Near Metro Station",
                        city="Bengaluru",
                        state="Karnataka",
                        postal_code="560038",
                        is_default=True,
                    ),
                    Address(
                        user_id=customer.id,
                        label="Work",
                        full_name="Aarav Sharma",
                        phone="9876543210",
                        street="18 Outer Ring Road, Bellandur",
                        landmark="Tech Park Tower B",
                        city="Bengaluru",
                        state="Karnataka",
                        postal_code="560103",
                        is_default=False,
                    ),
                ]
            )
            db.commit()

        now = datetime.now(timezone.utc)
        sample_coupons = [
            Coupon(
                code="FRESH10",
                description="10% off on orders of ₹200 or more (up to ₹100)",
                discount_type="percentage",
                discount_value=10.0,
                min_order_amount=200.0,
                max_discount_amount=100.0,
                expires_at=now + timedelta(days=30),
                is_active=True,
                per_user_limit=1,
            ),
            Coupon(
                code="SAVE50",
                description="Flat ₹50 off on orders of ₹300 or more",
                discount_type="flat",
                discount_value=50.0,
                min_order_amount=300.0,
                max_discount_amount=None,
                expires_at=now + timedelta(days=30),
                is_active=True,
                per_user_limit=1,
            ),
            Coupon(
                code="EXPIRED20",
                description="Expired sample coupon for validation testing",
                discount_type="percentage",
                discount_value=20.0,
                min_order_amount=100.0,
                max_discount_amount=100.0,
                expires_at=now - timedelta(days=7),
                is_active=True,
                per_user_limit=1,
            ),
        ]

        for c in sample_coupons:
            if not db.query(Coupon).filter(Coupon.code == c.code).first():
                db.add(c)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
    print("Seed completed. Demo customer: customer@freshcart.local / Password123!")
