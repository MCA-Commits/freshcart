from collections.abc import Iterator

from bson import ObjectId
from fastapi import Depends, HTTPException
from pymongo import ASCENDING, DESCENDING, MongoClient, ReturnDocument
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


def find_product_by_id(db: Database, product_id: ObjectId) -> dict | None:
    product = db.products.find_one({"_id": product_id})
    if product is not None:
        return product
    return db.catalogue_products.find_one({"_id": product_id})


def find_products_by_ids(db: Database, product_ids: list[ObjectId]) -> dict[ObjectId, dict]:
    if not product_ids:
        return {}
    result = {p["_id"]: p for p in db.products.find({"_id": {"$in": product_ids}})}
    missing = [pid for pid in product_ids if pid not in result]
    if missing:
        for p in db.catalogue_products.find({"_id": {"$in": missing}}):
            result[p["_id"]] = p
    return result


def decrement_product_stock(db: Database, product_id: ObjectId, quantity: int) -> dict | None:
    available_filter = {
        "$or": [
            {"isAvailable": True},
            {"isAvailable": {"$exists": False}, "available": True},
            {"isAvailable": {"$exists": False}, "available": {"$exists": False}},
        ]
    }
    query = {
        "_id": product_id,
        "stock": {"$gte": quantity},
        "isActive": {"$ne": False},
        **available_filter,
    }
    updated = db.products.find_one_and_update(
        query, {"$inc": {"stock": -quantity}}, return_document=ReturnDocument.AFTER
    )
    if updated is not None:
        return updated
    return db.catalogue_products.find_one_and_update(
        query, {"$inc": {"stock": -quantity}}, return_document=ReturnDocument.AFTER
    )


def restore_product_stock(db: Database, product_id: ObjectId, quantity: int) -> None:
    res = db.products.update_one({"_id": product_id}, {"$inc": {"stock": quantity}})
    if res.matched_count == 0:
        db.catalogue_products.update_one({"_id": product_id}, {"$inc": {"stock": quantity}})
