from datetime import datetime, time, timedelta, timezone

from .catalogue_db import get_products_collection

SEED_VERSION = 3


def _expiry_in_days(days: int) -> datetime:
    expiry_date = datetime.now(timezone.utc).date() + timedelta(days=days)
    return datetime.combine(expiry_date, time.min, tzinfo=timezone.utc)


def sample_products() -> list[dict]:
    return [
        {
            "sku": "FC-FRU-FUJ-001",
            "productName": "Alphonso Mangoes",
            "category": "Fruits",
            "description": "Sweet, juicy Alphonso mangoes from Ratnagiri.",
            "price": 180,
            "stock": 32,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FRU-APL-001",
            "productName": "Kashmiri Apples",
            "category": "Fruits",
            "description": "Crisp, naturally sweet apples grown in Kashmir.",
            "price": 220,
            "stock": 18,
            "lowStockThreshold": 6,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-FRU-BAN-002",
            "productName": "Robusta Bananas",
            "category": "Fruits",
            "description": "Fresh Robusta bananas, a popular everyday Indian fruit.",
            "price": 60,
            "stock": 0,
            "unit": "1 dozen",
            "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-FRU-STR-003",
            "productName": "Nagpur Oranges",
            "category": "Fruits",
            "description": "Juicy Nagpur oranges with a bright, sweet flavour.",
            "price": 80,
            "stock": 18,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "VEG-SPN-002",
            "productName": "Palak (Spinach)",
            "category": "Vegetables",
            "description": "Fresh Indian spinach leaves for dals, curries, and saag.",
            "price": 35,
            "stock": 4,
            "lowStockThreshold": 8,
            "expiryDate": _expiry_in_days(12),
            "unit": "1 bunch",
            "image": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-TOM-002",
            "productName": "Farm Fresh Tomatoes",
            "category": "Vegetables",
            "description": "Ripe tomatoes selected for everyday Indian cooking.",
            "price": 40,
            "stock": 11,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-AVO-003",
            "productName": "Fresh Potatoes",
            "category": "Vegetables",
            "description": "Everyday potatoes for curries, parathas, and snacks.",
            "price": 30,
            "stock": 20,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "DAI-MLK-003",
            "productName": "Toned Milk",
            "category": "Dairy",
            "description": "Fresh pasteurised toned milk for tea, coffee, and daily use.",
            "price": 68,
            "stock": 2,
            "lowStockThreshold": 6,
            "expiryDate": _expiry_in_days(5),
            "unit": "1 litre",
            "image": "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-DAI-YOG-002",
            "productName": "Fresh Curd",
            "category": "Dairy",
            "description": "Creamy set curd, a staple for meals and refreshments.",
            "price": 45,
            "stock": 12,
            "unit": "500 g",
            "image": "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-DAI-CHED-003",
            "productName": "Fresh Paneer",
            "category": "Dairy",
            "description": "Soft fresh paneer for curries, tikka, and home cooking.",
            "price": 90,
            "stock": 0,
            "unit": "200 g",
            "image": "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "BAK-BRD-004",
            "productName": "Whole Wheat Bread",
            "category": "Bakery",
            "description": "Soft whole wheat bread baked for everyday sandwiches and toast.",
            "price": 55,
            "stock": 0,
            "lowStockThreshold": 3,
            "expiryDate": _expiry_in_days(3),
            "unit": "400 g loaf",
            "image": "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BAK-CRO-002",
            "productName": "Fresh Pav",
            "category": "Bakery",
            "description": "Soft Mumbai-style pav, baked fresh for snacks and meals.",
            "price": 35,
            "stock": 14,
            "unit": "6 pieces",
            "image": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "PAN-RCE-005",
            "productName": "Basmati Rice",
            "category": "Pantry",
            "description": "Aromatic Indian basmati rice with long, fluffy grains.",
            "price": 90,
            "stock": 24,
            "lowStockThreshold": 6,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BEV-OJ-001",
            "productName": "Tender Coconut Water",
            "category": "Beverages",
            "description": "Refreshing tender coconut water, a natural Indian favourite.",
            "price": 60,
            "stock": 9,
            "unit": "200 ml",
            "image": "https://images.unsplash.com/photo-1534353473418-4cfa6c56fd38?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BEV-WATER-002",
            "productName": "Masala Chai Tea",
            "category": "Beverages",
            "description": "A fragrant blend of tea leaves and Indian chai spices.",
            "price": 180,
            "stock": 36,
            "unit": "250 g",
            "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-SNK-CHIPS-001",
            "productName": "Banana Chips",
            "category": "Snacks",
            "description": "Crispy banana chips, a popular savoury Indian snack.",
            "price": 50,
            "stock": 22,
            "unit": "200 g",
            "image": "https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-SNK-NUTS-002",
            "productName": "Masala Peanuts",
            "category": "Snacks",
            "description": "Crunchy roasted peanuts tossed with a lively Indian masala.",
            "price": 80,
            "stock": 7,
            "unit": "250 g",
            "image": "https://images.unsplash.com/photo-1536591375667-f41c6999a68f?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-FRU-POM-004",
            "productName": "Fresh Pomegranates (Anar)",
            "category": "Fruits",
            "description": "Ruby-red sweet Bhagawa pomegranates rich in antioxidants.",
            "price": 140,
            "stock": 20,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1541344999736-83eca272f6fc?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-ONI-004",
            "productName": "Red Onions (Pyaz)",
            "category": "Vegetables",
            "description": "Crisp Nasik red onions essential for everyday Indian cooking.",
            "price": 42,
            "stock": 35,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-VEG-CAR-005",
            "productName": "Ooty Carrots",
            "category": "Vegetables",
            "description": "Sweet, crunchy farm-fresh Ooty carrots ideal for curries and salads.",
            "price": 48,
            "stock": 16,
            "unit": "500 g",
            "image": "https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-DAI-GHE-004",
            "productName": "Desi Cow Ghee",
            "category": "Dairy",
            "description": "Traditional slow-clarified bilona cow ghee with rich aroma.",
            "price": 340,
            "stock": 10,
            "lowStockThreshold": 4,
            "expiryDate": _expiry_in_days(60),
            "unit": "500 ml",
            "image": "https://images.unsplash.com/photo-1631451095765-2c91616fc9e6?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BAK-BUN-003",
            "productName": "Garlic Herb Baguette",
            "category": "Bakery",
            "description": "Warm crusty artisan baguette baked with roasted garlic butter.",
            "price": 75,
            "stock": 9,
            "lowStockThreshold": 3,
            "expiryDate": _expiry_in_days(4),
            "unit": "250 g",
            "image": "https://images.unsplash.com/photo-1549931319-a545dcf3bc73?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-PAN-DAL-006",
            "productName": "Organic Toor Dal",
            "category": "Pantry",
            "description": "Unpolished protein-rich yellow pigeon peas for daily dal.",
            "price": 165,
            "stock": 28,
            "unit": "1 kg",
            "image": "https://images.unsplash.com/photo-1515543904379-3d757afe72e4?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-PAN-TUR-007",
            "productName": "Salem Turmeric Powder",
            "category": "Pantry",
            "description": "Pure high-curcumin ground turmeric sourced from Salem farms.",
            "price": 65,
            "stock": 19,
            "unit": "200 g",
            "image": "https://images.unsplash.com/photo-1615485500704-8e990f9900f7?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-BEV-COF-003",
            "productName": "South Indian Filter Coffee",
            "category": "Beverages",
            "description": "80:20 Chikmagalur Arabica coffee and chicory roast blend.",
            "price": 210,
            "stock": 15,
            "unit": "250 g",
            "image": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=900&q=85",
        },
        {
            "sku": "FC-SNK-MAKH-003",
            "productName": "Roasted Makhana (Fox Nuts)",
            "category": "Snacks",
            "description": "Lightly salted ghee-roasted lotus seeds for guilt-free snacking.",
            "price": 125,
            "stock": 14,
            "unit": "100 g",
            "image": "https://images.unsplash.com/photo-1599599810769-bcde5a160d32?auto=format&fit=crop&w=900&q=85",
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


def ensure_sample_products() -> None:
    collection = get_products_collection()
    database = collection.database
    marker = database.catalogue_metadata.find_one({"_id": "sample-products"})
    if (
        collection.count_documents({}) == 0
        or marker is None
        or marker.get("version", 0) < SEED_VERSION
    ):
        seed_products()
        database.catalogue_metadata.update_one(
            {"_id": "sample-products"},
            {"$set": {"version": SEED_VERSION}},
            upsert=True,
        )


if __name__ == "__main__":
    seed_products()
    print(f"Seeded {len(sample_products())} catalogue products.")
