from datetime import datetime, timedelta, timezone

from pymongo.database import Database

from .auth import hash_password
from .database import get_database


def seed_database(db: Database | None = None) -> None:
    db = db or get_database()
    now = datetime.now(timezone.utc)

    customer = db.users.find_one({"email": "customer@freshcart.local"})
    if not customer:
        customer_id = db.users.insert_one({
            "name": "Aarav Sharma",
            "email": "customer@freshcart.local",
            "password_hash": hash_password("Password123!"),
            "role": "customer",
            "createdAt": now,
        }).inserted_id
    else:
        customer_id = customer["_id"]
        if not customer.get("password_hash"):
            db.users.update_one(
                {"_id": customer_id},
                {"$set": {"password_hash": hash_password("Password123!")}},
            )

    if db.products.count_documents({}) == 0:
        db.products.insert_many([
            {
                "name": "Organic Alphonso Mangoes",
                "description": "Fresh handpicked Ratnagiri Alphonso mangoes.",
                "price": 240.0,
                "image": "https://placehold.co/300x220?text=Mangoes",
                "category": "Fruits",
                "unit": "1 kg",
                "stock": 15,
                "isAvailable": True,
            },
            {
                "name": "Farm Fresh Whole Milk",
                "description": "Pasteurized A2 cow milk.",
                "price": 68.0,
                "image": "https://placehold.co/300x220?text=Fresh+Milk",
                "category": "Dairy",
                "unit": "1 L",
                "stock": 25,
                "isAvailable": True,
            },
            {
                "name": "Whole Wheat Sourdough Bread",
                "description": "Artisan slow-fermented whole wheat loaf.",
                "price": 95.0,
                "image": "https://placehold.co/300x220?text=Bread",
                "category": "Bakery",
                "unit": "400 g",
                "stock": 12,
                "isAvailable": True,
            },
            {
                "name": "Basmati Aged Rice",
                "description": "Extra-long grain aromatic basmati rice.",
                "price": 320.0,
                "image": "https://placehold.co/300x220?text=Basmati+Rice",
                "category": "Staples",
                "unit": "2 kg",
                "stock": 8,
                "isAvailable": True,
            },
            {
                "name": "Hass Avocados",
                "description": "Imported avocados (out of stock sample).",
                "price": 180.0,
                "image": "https://placehold.co/300x220?text=Avocados",
                "category": "Fruits",
                "unit": "2 pcs",
                "stock": 0,
                "isAvailable": True,
            },
        ])

    if db.addresses.count_documents({"userId": customer_id}) == 0:
        db.addresses.insert_many([
            {
                "userId": customer_id,
                "label": "Home",
                "fullName": "Aarav Sharma",
                "phone": "9876543210",
                "street": "42 MG Road, Indiranagar",
                "landmark": "Near Metro Station",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postalCode": "560038",
                "isDefault": True,
                "createdAt": now,
                "updatedAt": now,
            },
            {
                "userId": customer_id,
                "label": "Work",
                "fullName": "Aarav Sharma",
                "phone": "9876543210",
                "street": "18 Outer Ring Road, Bellandur",
                "landmark": "Tech Park Tower B",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postalCode": "560103",
                "isDefault": False,
                "createdAt": now,
                "updatedAt": now,
            },
        ])

    coupons = [
        {
            "code": "FRESH10",
            "description": "10% off on orders of ₹200 or more (up to ₹100)",
            "discountType": "percentage",
            "discountValue": 10.0,
            "minOrderAmount": 200.0,
            "maxDiscountAmount": 100.0,
            "expiresAt": now + timedelta(days=30),
            "isActive": True,
            "usageLimit": None,
            "usedCount": 0,
            "perUserLimit": 1,
        },
        {
            "code": "SAVE50",
            "description": "Flat ₹50 off on orders of ₹300 or more",
            "discountType": "flat",
            "discountValue": 50.0,
            "minOrderAmount": 300.0,
            "maxDiscountAmount": None,
            "expiresAt": now + timedelta(days=30),
            "isActive": True,
            "usageLimit": None,
            "usedCount": 0,
            "perUserLimit": 1,
        },
        {
            "code": "EXPIRED20",
            "description": "Expired sample coupon for validation testing",
            "discountType": "percentage",
            "discountValue": 20.0,
            "minOrderAmount": 100.0,
            "maxDiscountAmount": 100.0,
            "expiresAt": now - timedelta(days=7),
            "isActive": True,
            "usageLimit": None,
            "usedCount": 0,
            "perUserLimit": 1,
        },
    ]
    for coupon in coupons:
        db.coupons.update_one(
            {"code": coupon["code"]},
            {"$setOnInsert": coupon},
            upsert=True,
        )


if __name__ == "__main__":
    seed_database()
    print("Seed completed. Demo customer: customer@freshcart.local / Password123!")
