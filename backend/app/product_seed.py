from datetime import datetime, time, timedelta, timezone

from .catalogue_db import get_products_collection


def _expiry_in_days(days: int) -> datetime:
    expiry_date = datetime.now(timezone.utc).date() + timedelta(days=days)
    return datetime.combine(expiry_date, time.min, tzinfo=timezone.utc)


def sample_products() -> list[dict]:
    return [
        {
            "sku": "FC-FRU-FUJ-001",
            "productName": "Fuji Apples",
            "category": "Fruits",
            "description": "Crisp, naturally sweet Fuji apples, perfect for snacking or lunchboxes.",
            "price": 180,
            "stock": 32,
            "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FRU-APL-001",
            "productName": "Honeycrisp Apples",
            "category": "Fruits",
            "description": "Crisp, sweet apples sold by the bag.",
            "price": 349,
            "stock": 18,
            "lowStockThreshold": 6,
            "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-FRU-BAN-002",
            "productName": "Organic Bananas",
            "category": "Fruits",
            "description": "Ripe organic bananas with a creamy texture and plenty of natural sweetness.",
            "price": 60,
            "stock": 0,
            "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-FRU-STR-003",
            "productName": "Strawberries",
            "category": "Fruits",
            "description": "Juicy, bright-red strawberries selected for freshness and flavour.",
            "price": 120,
            "stock": 18,
            "image": "https://images.unsplash.com/photo-1464965911861-746a04b4bca6?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "VEG-SPN-002",
            "productName": "Baby Spinach",
            "category": "Vegetables",
            "description": "Tender pre-washed baby spinach leaves for salads, smoothies, and cooking.",
            "price": 35,
            "stock": 4,
            "lowStockThreshold": 8,
            "expiryDate": _expiry_in_days(12),
            "image": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-TOM-002",
            "productName": "Heirloom Tomatoes",
            "category": "Vegetables",
            "description": "Colourful, ripe heirloom tomatoes with a rich garden-fresh taste.",
            "price": 80,
            "stock": 11,
            "image": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-AVO-003",
            "productName": "Avocados",
            "category": "Vegetables",
            "description": "Creamy Hass avocados, ready to make toast, salads, and dips.",
            "price": 70,
            "stock": 20,
            "image": "https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "DAI-MLK-003",
            "productName": "Whole Milk",
            "category": "Dairy",
            "description": "Fresh whole milk from local farms, gently pasteurised and kept chilled.",
            "price": 68,
            "stock": 2,
            "lowStockThreshold": 6,
            "expiryDate": _expiry_in_days(5),
            "image": "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-DAI-YOG-002",
            "productName": "Greek Yogurt",
            "category": "Dairy",
            "description": "Thick and creamy plain Greek yogurt, high in protein and made with live cultures.",
            "price": 90,
            "stock": 12,
            "image": "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-DAI-CHED-003",
            "productName": "Farmhouse Cheddar",
            "category": "Dairy",
            "description": "Mature farmhouse cheddar with a satisfying, full-bodied flavour.",
            "price": 220,
            "stock": 0,
            "image": "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "BAK-BRD-004",
            "productName": "Sourdough Bread",
            "category": "Bakery",
            "description": "Small-batch sourdough loaf with a crisp crust and soft, tangy centre.",
            "price": 180,
            "stock": 0,
            "lowStockThreshold": 3,
            "expiryDate": _expiry_in_days(3),
            "image": "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BAK-CRO-002",
            "productName": "Butter Croissants",
            "category": "Bakery",
            "description": "Golden, flaky all-butter croissants baked fresh each morning.",
            "price": 120,
            "stock": 14,
            "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "PAN-RCE-005",
            "productName": "Jasmine Rice",
            "category": "Pantry",
            "description": "Fragrant long-grain jasmine rice.",
            "price": 90,
            "stock": 24,
            "lowStockThreshold": 6,
            "image": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BEV-OJ-001",
            "productName": "Cold-Pressed Orange Juice",
            "category": "Beverages",
            "description": "A refreshing bottle of cold-pressed orange juice with no added sugar.",
            "price": 120,
            "stock": 9,
            "image": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BEV-WATER-002",
            "productName": "Sparkling Water",
            "category": "Beverages",
            "description": "Lightly sparkling mineral water for a crisp, refreshing drink.",
            "price": 40,
            "stock": 36,
            "image": "https://images.unsplash.com/photo-1606168094336-48f2057b4c85?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-SNK-CHIPS-001",
            "productName": "Sea Salt Potato Chips",
            "category": "Snacks",
            "description": "Crunchy kettle-cooked potato chips seasoned simply with sea salt.",
            "price": 30,
            "stock": 22,
            "image": "https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-SNK-NUTS-002",
            "productName": "Mixed Nuts",
            "category": "Snacks",
            "description": "A wholesome blend of roasted almonds, cashews, and pecans.",
            "price": 180,
            "stock": 7,
            "image": "https://images.unsplash.com/photo-1536591375667-f41c6999a68f?auto=format&fit=crop&w=900&q=85",
        },
    ]


def seed_products() -> None:
    collection = get_products_collection()
    now = datetime.now(timezone.utc)
    for product in sample_products():
        document = {
            **product,
            "sku": product["sku"].upper(),
            "lowStockThreshold": product.get("lowStockThreshold", 5),
            "isActive": True,
            "createdAt": now,
        }
        collection.update_one(
            {"sku": document["sku"]},
            {"$set": document},
            upsert=True,
        )


if __name__ == "__main__":
    seed_products()
    print(f"Seeded {len(sample_products())} catalogue products.")
