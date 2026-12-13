from datetime import datetime, timedelta, timezone

from pymongo.database import Database

from .middleware.auth import hash_password
from .config.database import get_database


def seed_database(db: Database | None = None) -> None:
    db = db if db is not None else get_database()
    now = datetime.now(timezone.utc)

    customer = db.users.find_one({"email": "customer@freshcart.local"})
    if not customer:
        customer_id = db.users.insert_one({
            "name": "Aarav Sharma",
            "email": "customer@freshcart.local",
            "phone": "9876543210",
            "password_hash": hash_password("Password123!"),
            "role": "customer",
            "tokenVersion": 0,
            "createdAt": now,
        }).inserted_id
    else:
        customer_id = customer["_id"]
        updates = {}
        if not customer.get("password_hash"):
            updates["password_hash"] = hash_password("Password123!")
        if not customer.get("phone"):
            updates["phone"] = "9876543210"
        if updates:
            db.users.update_one({"_id": customer_id}, {"$set": updates})

    admin_user = db.users.find_one({"email": "admin@freshcart.local"})
    if not admin_user:
        db.users.insert_one({
            "name": "FreshCart Admin",
            "email": "admin@freshcart.local",
            "phone": "9000000001",
            "password_hash": hash_password("Admin@1234"),
            "role": "admin",
            "tokenVersion": 0,
            "createdAt": now,
        })
    elif not admin_user.get("password_hash"):
        db.users.update_one(
            {"_id": admin_user["_id"]},
            {"$set": {"password_hash": hash_password("Admin@1234"), "role": "admin"}},
        )

    default_categories = [
        ("Fruits", "Fresh seasonal fruits harvested daily."),
        ("Vegetables", "Crisp farm-fresh greens and vegetables."),
        ("Dairy", "Milk, curd, paneer, and chilled dairy staples."),
        ("Bakery", "Freshly baked loaves, pav, and bakery items."),
        ("Beverages", "Tender coconut water, teas, and refreshing drinks."),
        ("Snacks", "Savory Indian snacks and roasted munchies."),
        ("Pantry", "Basmati rice, grains, spices, and pantry essentials."),
        ("Frozen foods", "Frozen vegetables, meals, and desserts."),
        ("Meat & seafood", "Fresh and frozen protein."),
        ("Household", "Cleaning and everyday household supplies."),
        ("Personal care", "Health, hygiene, and personal products."),
        ("Baby care", "Food and essentials for babies."),
        ("Pet supplies", "Food and care products for pets."),
    ]
    for cat_name, cat_desc in default_categories:
        db.categories.update_one(
            {"name": cat_name},
            {
                "$setOnInsert": {
                    "name": cat_name,
                    "description": cat_desc,
                    "is_active": True,
                    "created_at": now,
                }
            },
            upsert=True,
        )

    if db.products.count_documents({}) == 0 and db.catalogue_products.count_documents({}) == 0:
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

    extra_customers = [
        ("Priya Nair", "priya@freshcart.local", "9845012345", now - timedelta(days=45)),
        ("Rohan Verma", "rohan@freshcart.local", "9886054321", now - timedelta(days=12)),
    ]
    extra_ids = []
    for cname, cemail, cphone, cdate in extra_customers:
        existing_c = db.users.find_one({"email": cemail})
        if not existing_c:
            cid = db.users.insert_one({
                "name": cname,
                "email": cemail,
                "phone": cphone,
                "password_hash": hash_password("Password123!"),
                "role": "customer",
                "tokenVersion": 0,
                "createdAt": cdate,
            }).inserted_id
            extra_ids.append(cid)
        else:
            extra_ids.append(existing_c["_id"])

    if db.orders.count_documents({}) == 0:
        sample_p1 = db.catalogue_products.find_one({"sku": "FC-FRU-FUJ-001"}) or db.catalogue_products.find_one()
        sample_p2 = db.catalogue_products.find_one({"sku": "PAN-RCE-005"}) or sample_p1
        if sample_p1 and sample_p2:
            p1_price = float(sample_p1.get("price", 180))
            p2_price = float(sample_p2.get("price", 90))
            demo_addr = {
                "label": "Home",
                "name": "Aarav Sharma",
                "fullName": "Aarav Sharma",
                "phone": "9876543210",
                "line1": "42 MG Road, Indiranagar",
                "street": "42 MG Road, Indiranagar",
                "line2": "Near Metro Station",
                "landmark": "Near Metro Station",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postalCode": "560038",
            }
            sample_orders = [
                {
                    "orderId": "ORD-DEMO-1001",
                    "userId": customer_id,
                    "products": [
                        {
                            "productId": sample_p1["_id"],
                            "productName": sample_p1.get("productName", "Alphonso Mangoes"),
                            "productImage": sample_p1.get("image", ""),
                            "quantity": 2,
                            "price": p1_price,
                            "subtotal": p1_price * 2,
                        }
                    ],
                    "deliveryAddress": demo_addr,
                    "subtotal": p1_price * 2,
                    "deliveryCharge": 40.0 if p1_price * 2 < 500 else 0.0,
                    "discount": 0.0,
                    "totalAmount": p1_price * 2 + (40.0 if p1_price * 2 < 500 else 0.0),
                    "couponCode": None,
                    "paymentMethod": "UPI",
                    "upiId": "aarav@upi",
                    "paymentStatus": "Demo Paid",
                    "orderStatus": "Delivered",
                    "estimatedDeliveryDate": now - timedelta(days=2),
                    "statusHistory": [
                        {"status": "Delivered", "description": "Delivered at doorstep", "updatedAt": now - timedelta(days=2)}
                    ],
                    "createdAt": now - timedelta(days=3),
                    "updatedAt": now - timedelta(days=2),
                },
                {
                    "orderId": "ORD-DEMO-1002",
                    "userId": extra_ids[0],
                    "products": [
                        {
                            "productId": sample_p2["_id"],
                            "productName": sample_p2.get("productName", "Basmati Rice"),
                            "productImage": sample_p2.get("image", ""),
                            "quantity": 3,
                            "price": p2_price,
                            "subtotal": p2_price * 3,
                        }
                    ],
                    "deliveryAddress": {**demo_addr, "name": "Priya Nair", "fullName": "Priya Nair"},
                    "subtotal": p2_price * 3,
                    "deliveryCharge": 40.0 if p2_price * 3 < 500 else 0.0,
                    "discount": 0.0,
                    "totalAmount": p2_price * 3 + (40.0 if p2_price * 3 < 500 else 0.0),
                    "couponCode": None,
                    "paymentMethod": "COD",
                    "upiId": None,
                    "paymentStatus": "Pending",
                    "orderStatus": "Confirmed",
                    "estimatedDeliveryDate": now + timedelta(days=2),
                    "statusHistory": [
                        {"status": "Confirmed", "description": "Order confirmed by store", "updatedAt": now - timedelta(days=1)}
                    ],
                    "createdAt": now - timedelta(days=1),
                    "updatedAt": now - timedelta(days=1),
                },
                {
                    "orderId": "ORD-DEMO-1003",
                    "userId": extra_ids[1],
                    "products": [
                        {
                            "productId": sample_p1["_id"],
                            "productName": sample_p1.get("productName", "Alphonso Mangoes"),
                            "productImage": sample_p1.get("image", ""),
                            "quantity": 1,
                            "price": p1_price,
                            "subtotal": p1_price,
                        }
                    ],
                    "deliveryAddress": {**demo_addr, "name": "Rohan Verma", "fullName": "Rohan Verma"},
                    "subtotal": p1_price,
                    "deliveryCharge": 40.0,
                    "discount": 0.0,
                    "totalAmount": p1_price + 40.0,
                    "couponCode": None,
                    "paymentMethod": "COD",
                    "upiId": None,
                    "paymentStatus": "Pending",
                    "orderStatus": "Cancelled",
                    "estimatedDeliveryDate": now - timedelta(days=4),
                    "statusHistory": [
                        {"status": "Cancelled", "description": "Customer cancelled", "updatedAt": now - timedelta(days=5)}
                    ],
                    "createdAt": now - timedelta(days=5),
                    "updatedAt": now - timedelta(days=5),
                },
            ]
            db.orders.insert_many(sample_orders)


if __name__ == "__main__":
    seed_database()
    print("Seed completed. Customer: customer@freshcart.local / Password123! | Admin: admin@freshcart.local / Admin@1234")
