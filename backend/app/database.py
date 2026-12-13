from collections.abc import Iterator

from bson import ObjectId
from fastapi import Depends, HTTPException
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

from .config import get_settings

_client: MongoClient | None = None


def get_mongo_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(
            get_settings().mongo_uri,
            serverSelectionTimeoutMS=5000,
            tz_aware=True,
        )
    return _client


def get_database() -> Database:
    return get_mongo_client().get_default_database()


def get_db() -> Iterator[Database]:
    yield get_database()


def parse_object_id(value: str, label: str = "ID") -> ObjectId:
    if not ObjectId.is_valid(str(value)):
        raise HTTPException(status_code=400, detail=f"Invalid {label}.")
    return ObjectId(str(value))


def init_db() -> None:
    get_mongo_client().admin.command("ping")
    db = get_database()
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.products.create_index([("category", ASCENDING), ("name", ASCENDING)])
    db.catalogue_products.create_index("sku", unique=True, sparse=True)
    db.catalogue_products.create_index(
        [("productName", "text"), ("category", "text")]
    )
    db.carts.create_index([("userId", ASCENDING)], unique=True)
    db.addresses.create_index([("userId", ASCENDING), ("isDefault", DESCENDING)])
    db.coupons.create_index([("code", ASCENDING)], unique=True)
    db.coupon_usages.create_index(
        [("couponId", ASCENDING), ("userId", ASCENDING)], unique=True
    )
    db.orders.create_index([("orderId", ASCENDING)], unique=True)
    db.orders.create_index([("userId", ASCENDING), ("createdAt", DESCENDING)])
    db.orders.create_index(
        [("userId", ASCENDING), ("idempotencyKey", ASCENDING)],
        unique=True,
        partialFilterExpression={"idempotencyKey": {"$type": "string"}},
    )
