from datetime import datetime, timedelta, timezone
from .auth import hash_password
from .database import SessionLocal, init_db
from .models import Address, Coupon, Product, User

# Catalogue imported from Member 2 (products branch: backend/data/products.js)
PRODUCTS_CATALOGUE = [
    {
        "name": "Fuji Apples",
        "category": "Fruits",
        "description": "Crisp, naturally sweet Fuji apples, perfect for snacking or lunchboxes.",
        "price": 3.49,
        "stock": 32,
        "unit": "1 lb",
        "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Organic Bananas",
        "category": "Fruits",
        "description": "Ripe organic bananas with a creamy texture and plenty of natural sweetness.",
        "price": 1.99,
        "stock": 0,
        "unit": "1 bunch",
        "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Strawberries",
        "category": "Fruits",
        "description": "Juicy, bright-red strawberries selected for freshness and flavour.",
        "price": 4.29,
        "stock": 18,
        "unit": "1 lb",
        "image": "https://images.unsplash.com/photo-1464965911861-746a04b4bca6?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Baby Spinach",
        "category": "Vegetables",
        "description": "Tender pre-washed baby spinach leaves for salads, smoothies, and cooking.",
        "price": 2.79,
        "stock": 24,
        "unit": "5 oz",
        "image": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Heirloom Tomatoes",
        "category": "Vegetables",
        "description": "Colourful, ripe heirloom tomatoes with a rich garden-fresh taste.",
        "price": 3.99,
        "stock": 11,
        "unit": "1 lb",
        "image": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Avocados",
        "category": "Vegetables",
        "description": "Creamy Hass avocados, ready to make toast, salads, and dips.",
        "price": 2.49,
        "stock": 20,
        "unit": "2 pcs",
        "image": "https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Whole Milk",
        "category": "Dairy",
        "description": "Fresh whole milk from local farms, gently pasteurised and kept chilled.",
        "price": 3.59,
        "stock": 15,
        "unit": "1 gal",
        "image": "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Greek Yogurt",
        "category": "Dairy",
        "description": "Thick and creamy plain Greek yogurt, high in protein and made with live cultures.",
        "price": 5.29,
        "stock": 12,
        "unit": "32 oz",
        "image": "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Farmhouse Cheddar",
        "category": "Dairy",
        "description": "Mature farmhouse cheddar with a satisfying, full-bodied flavour.",
        "price": 6.49,
        "stock": 0,
        "unit": "8 oz",
        "image": "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Sourdough Loaf",
        "category": "Bakery",
        "description": "Slow-fermented sourdough with a crisp crust and soft, tangy centre.",
        "price": 5.50,
        "stock": 8,
        "unit": "1 loaf",
        "image": "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Butter Croissants",
        "category": "Bakery",
        "description": "Golden, flaky all-butter croissants baked fresh each morning.",
        "price": 4.75,
        "stock": 14,
        "unit": "4 pcs",
        "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Cold-Pressed Orange Juice",
        "category": "Beverages",
        "description": "A refreshing bottle of cold-pressed orange juice with no added sugar.",
        "price": 4.99,
        "stock": 9,
        "unit": "52 fl oz",
        "image": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Sparkling Water",
        "category": "Beverages",
        "description": "Lightly sparkling mineral water for a crisp, refreshing drink.",
        "price": 1.49,
        "stock": 36,
        "unit": "1 L",
        "image": "https://images.unsplash.com/photo-1606168094336-48f2057b4c85?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Sea Salt Potato Chips",
        "category": "Snacks",
        "description": "Crunchy kettle-cooked potato chips seasoned simply with sea salt.",
        "price": 2.99,
        "stock": 22,
        "unit": "8 oz",
        "image": "https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=900&q=85",
    },
    {
        "name": "Mixed Nuts",
        "category": "Snacks",
        "description": "A wholesome blend of roasted almonds, cashews, and pecans.",
        "price": 7.99,
        "stock": 7,
        "unit": "12 oz",
        "image": "https://images.unsplash.com/photo-1536591375667-f41c6999a68f?auto=format&fit=crop&w=900&q=85",
    },
]


def seed_database():
    init_db()
    db = SessionLocal()
    try:
        customer = db.query(User).filter(User.email == "customer@freshcart.local").first()
        if not customer:
            customer = User(
                name="Aarav Sharma",
                email="customer@freshcart.local",
                phone="9876543210",
                password_hash=hash_password("FreshCart@123"),
                role="customer",
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
        else:
            if not customer.phone:
                customer.phone = "9876543210"
            customer.password_hash = hash_password("FreshCart@123")
            db.commit()

        for item in PRODUCTS_CATALOGUE:
            existing = db.query(Product).filter(Product.name == item["name"]).first()
            if not existing:
                db.add(Product(**item, is_available=True))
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
                description="10% off on orders of $10.00 or more (up to $10.00)",
                discount_type="percentage",
                discount_value=10.0,
                min_order_amount=10.0,
                max_discount_amount=10.0,
                expires_at=now + timedelta(days=30),
                is_active=True,
                per_user_limit=1,
            ),
            Coupon(
                code="SAVE5",
                description="Flat $5.00 off on orders of $20.00 or more",
                discount_type="flat",
                discount_value=5.0,
                min_order_amount=20.0,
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
                min_order_amount=5.0,
                max_discount_amount=10.0,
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
    print("Seed completed. Demo customer: customer@freshcart.local / FreshCart@123")
