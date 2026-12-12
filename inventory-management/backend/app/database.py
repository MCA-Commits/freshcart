import os
from typing import Any

from fastapi import Request
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database


def create_mongo_client() -> MongoClient[dict[str, Any]]:
    return MongoClient(
        os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        serverSelectionTimeoutMS=5000,
        tz_aware=True,
    )


def get_database_name() -> str:
    return os.getenv("MONGODB_DATABASE", "freshcart_inventory")


def create_indexes(database: Database[dict[str, Any]]) -> None:
    database.categories.create_index([("name", ASCENDING)], unique=True)
    database.products.create_index([("sku", ASCENDING)], unique=True)
    database.products.create_index([("name", ASCENDING)])
    database.products.create_index([("category_id", ASCENDING)])
    database.products.create_index(
        [("is_active", ASCENDING), ("quantity", ASCENDING), ("expiry_date", ASCENDING)]
    )
    database.products.create_index(
        [("stock_movements.created_at", DESCENDING), ("stock_movements._id", DESCENDING)]
    )


def get_db(request: Request) -> Database[dict[str, Any]]:
    return request.app.state.database
