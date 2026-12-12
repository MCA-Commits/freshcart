from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from bson import ObjectId
from pymongo.database import Database

from app.models import product_to_document, utc_now


def seed_sample_data(database: Database[dict[str, Any]]) -> bool:
    if database.products.find_one({}, {"_id": 1}) is not None:
        return False

    category_descriptions = {
        "Fresh produce": "Fruit and vegetables",
        "Dairy & eggs": "Chilled dairy and everyday eggs",
        "Bakery": "Freshly baked essentials",
        "Pantry": "Long-life cupboard staples",
    }
    category_ids = {}
    for name, description in category_descriptions.items():
        database.categories.update_one(
            {"name": name},
            {
                "$setOnInsert": {
                    "name": name,
                    "description": description,
                    "is_active": True,
                    "created_at": utc_now(),
                }
            },
            upsert=True,
        )
        category_ids[name] = database.categories.find_one({"name": name})["_id"]

    samples = [
        {
            "sku": "FRU-APL-001",
            "name": "Honeycrisp Apples",
            "description": "Crisp, sweet apples sold by the bag.",
            "category_id": str(category_ids["Fresh produce"]),
            "price": Decimal("3.49"),
            "quantity": 18,
            "low_stock_threshold": 6,
        },
        {
            "sku": "VEG-SPN-002",
            "name": "Baby Spinach",
            "description": "Washed baby spinach leaves.",
            "category_id": str(category_ids["Fresh produce"]),
            "price": Decimal("2.79"),
            "quantity": 4,
            "low_stock_threshold": 8,
            "expiry_date": date.today() + timedelta(days=12),
        },
        {
            "sku": "DAI-MLK-003",
            "name": "Whole Milk",
            "description": "Fresh whole milk, one litre.",
            "category_id": str(category_ids["Dairy & eggs"]),
            "price": Decimal("4.25"),
            "quantity": 2,
            "low_stock_threshold": 6,
            "expiry_date": date.today() + timedelta(days=5),
        },
        {
            "sku": "BAK-BRD-004",
            "name": "Sourdough Bread",
            "description": "Small-batch sourdough loaf.",
            "category_id": str(category_ids["Bakery"]),
            "price": Decimal("5.50"),
            "quantity": 0,
            "low_stock_threshold": 3,
            "expiry_date": date.today() + timedelta(days=3),
        },
        {
            "sku": "PAN-RCE-005",
            "name": "Jasmine Rice",
            "description": "Fragrant long-grain rice.",
            "category_id": str(category_ids["Pantry"]),
            "price": Decimal("8.99"),
            "quantity": 24,
            "low_stock_threshold": 6,
        },
    ]
    documents = []
    for sample in samples:
        document = product_to_document(sample)
        document["_id"] = ObjectId()
        document["stock_movements"] = []
        if document["quantity"] > 0:
            document["stock_movements"].append(
                {
                    "_id": ObjectId(),
                    "product_id": document["_id"],
                    "product_name": document["name"],
                    "quantity_change": document["quantity"],
                    "reason": "Sample opening stock",
                    "actor": "Sample data",
                    "created_at": utc_now(),
                }
            )
        documents.append(document)
    database.products.insert_many(documents)
    return True
