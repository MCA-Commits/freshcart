from collections.abc import Iterator
from datetime import date, datetime, time, timezone
from decimal import Decimal
import os
from pathlib import Path
from typing import Any

from bson import ObjectId, json_util
from bson.decimal128 import Decimal128
from fastapi import Depends, HTTPException
from pymongo import ASCENDING, DESCENDING, MongoClient, ReturnDocument
from pymongo.database import Database
from pymongo.errors import ConfigurationError

from .settings import get_settings

_client: Any | None = None


def uses_mongomock_fallback() -> bool:
    return os.getenv("MONGODB_FALLBACK", "").strip().lower() == "mongomock"


def mongomock_snapshot_path() -> Path:
    configured_path = os.getenv("MONGOMOCK_DATA_PATH", "").strip()
    if configured_path:
        return Path(configured_path)
    if os.getenv("VERCEL"):
        return Path("/tmp/freshcart.json")
    return Path(__file__).resolve().parents[1] / "data" / "freshcart.json"


def get_mongo_client() -> Any:
    global _client
    if _client is None:
        if uses_mongomock_fallback():
            import mongomock

            _client = mongomock.MongoClient(
                get_settings().mongo_uri,
                tz_aware=True,
            )
        else:
            _client = MongoClient(
                get_settings().mongo_uri,
                serverSelectionTimeoutMS=5000,
                tz_aware=True,
            )
    return _client


def get_database() -> Database:
    client = get_mongo_client()
    try:
        return client.get_default_database()
    except ConfigurationError:
        return client[os.getenv("MONGO_DB_NAME", "freshcart")]


def get_db() -> Iterator[Database]:
    yield get_database()


def load_mock_snapshot(database: Database, path: Path) -> None:
    if not path.is_file() or database.list_collection_names():
        return
    snapshot = json_util.loads(path.read_text(encoding="utf-8"))
    if not isinstance(snapshot, dict):
        raise ValueError(f"Invalid database snapshot at {path}")
    for collection_name, documents in snapshot.items():
        if not isinstance(collection_name, str) or not isinstance(documents, list):
            raise ValueError(f"Invalid database snapshot at {path}")
        if documents:
            database[collection_name].insert_many(documents)


def save_mock_snapshot(database: Database, path: Path) -> None:
    snapshot = {
        collection_name: list(database[collection_name].find())
        for collection_name in database.list_collection_names()
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(f"{path.suffix}.tmp")
    temporary_path.write_text(json_util.dumps(snapshot), encoding="utf-8")
    temporary_path.replace(path)


def parse_object_id(value: str, label: str = "ID") -> ObjectId:
    if not ObjectId.is_valid(str(value)):
        raise HTTPException(status_code=400, detail=f"Invalid {label}.")
    return ObjectId(str(value))


def init_db() -> None:
    if not uses_mongomock_fallback():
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
    db.token_blacklists.create_index([("jti", ASCENDING)], unique=True)
    db.token_blacklists.create_index([("expiresAt", ASCENDING)], expireAfterSeconds=0)
    db.categories.create_index([("name", ASCENDING)], unique=True)
    db.stock_movements.create_index([("createdAt", DESCENDING)])
    db.stock_movements.create_index([("productId", ASCENDING), ("createdAt", DESCENDING)])


def to_float(value) -> float:
    if value is None:
        return 0.0
    if isinstance(value, Decimal128):
        return float(value.to_decimal())
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def _normalize_product_doc(product: dict | None) -> dict | None:
    if product is None:
        return None
    if "price" in product:
        product["price"] = to_float(product["price"])
    if "stock" not in product and "quantity" in product:
        product["stock"] = int(product["quantity"])
    return product


def find_product_by_id(db: Database, product_id: ObjectId) -> dict | None:
    product = db.products.find_one({"_id": product_id})
    if product is not None:
        return _normalize_product_doc(product)
    return _normalize_product_doc(db.catalogue_products.find_one({"_id": product_id}))


def find_products_by_ids(db: Database, product_ids: list[ObjectId]) -> dict[ObjectId, dict]:
    if not product_ids:
        return {}
    result = {
        p["_id"]: _normalize_product_doc(p)
        for p in db.products.find({"_id": {"$in": product_ids}})
    }
    missing = [pid for pid in product_ids if pid not in result]
    if missing:
        for p in db.catalogue_products.find({"_id": {"$in": missing}}):
            result[p["_id"]] = _normalize_product_doc(p)
    return result


def is_product_expired(product: dict) -> bool:
    expiry = product.get("expiryDate") or product.get("expiry_date")
    if not expiry:
        return False
    expiry_day = (
        expiry.date()
        if isinstance(expiry, datetime)
        else date.fromisoformat(str(expiry)[:10])
    )
    return expiry_day < datetime.now(timezone.utc).date()


def is_product_sellable(product: dict | None) -> tuple[bool, str | None]:
    if not product:
        return False, "This product is currently unavailable."
    if product.get("isActive", product.get("is_active", True)) is False:
        return False, "This product is currently unavailable."
    if not bool(product.get("isAvailable", product.get("available", True))):
        return False, "This product is currently unavailable."
    if is_product_expired(product):
        return False, "This product has expired and is unavailable."
    return True, None


def decrement_product_stock(db: Database, product_id: ObjectId, quantity: int) -> dict | None:
    today_start = datetime.combine(
        datetime.now(timezone.utc).date(), time.min, tzinfo=timezone.utc
    )
    available_filter = {
        "$or": [
            {"isAvailable": True},
            {"isAvailable": {"$exists": False}, "available": True},
            {"isAvailable": {"$exists": False}, "available": {"$exists": False}},
        ]
    }
    expiry_filter = {
        "$or": [
            {"expiryDate": {"$exists": False}},
            {"expiryDate": None},
            {"expiryDate": {"$gte": today_start}},
        ]
    }
    query = {
        "_id": product_id,
        "stock": {"$gte": quantity},
        "isActive": {"$ne": False},
        "is_active": {"$ne": False},
        "$and": [available_filter, expiry_filter],
    }
    now = datetime.now(timezone.utc)
    updated = db.products.find_one_and_update(
        query, {"$inc": {"stock": -quantity}}, return_document=ReturnDocument.AFTER
    )
    if updated is not None:
        new_stock = int(updated.get("stock", 0))
        movement = {
            "_id": ObjectId(),
            "product_id": product_id,
            "product_name": updated.get("name") or updated.get("productName") or "Product",
            "quantity_change": -quantity,
            "reason": "Customer order",
            "actor": "checkout",
            "created_at": now,
        }
        db.products.update_one(
            {"_id": product_id},
            {
                "$set": {"quantity": new_stock, "updated_at": now},
                "$push": {"stock_movements": movement},
            },
        )
        db.catalogue_products.update_one(
            {"_id": product_id},
            {
                "$set": {
                    "stock": new_stock,
                    "isAvailable": bool(updated.get("isActive", updated.get("is_active", True))) and new_stock > 0,
                    "updatedAt": now,
                }
            },
        )
        updated["quantity"] = new_stock
        return updated

    updated_cat = db.catalogue_products.find_one_and_update(
        query, {"$inc": {"stock": -quantity}}, return_document=ReturnDocument.AFTER
    )
    if updated_cat is not None:
        new_stock = int(updated_cat.get("stock", 0))
        db.products.update_one(
            {"_id": product_id},
            {"$set": {"stock": new_stock, "quantity": new_stock, "updated_at": now}},
        )
    return updated_cat


def restore_product_stock(db: Database, product_id: ObjectId, quantity: int) -> None:
    now = datetime.now(timezone.utc)
    res = db.products.find_one_and_update(
        {"_id": product_id},
        {"$inc": {"stock": quantity, "quantity": quantity}, "$set": {"updated_at": now}},
        return_document=ReturnDocument.AFTER,
    )
    if res is not None:
        movement = {
            "_id": ObjectId(),
            "product_id": product_id,
            "product_name": res.get("name") or res.get("productName") or "Product",
            "quantity_change": quantity,
            "reason": "Order cancelled",
            "actor": "orders",
            "created_at": now,
        }
        db.products.update_one({"_id": product_id}, {"$push": {"stock_movements": movement}})
        new_stock = int(res.get("stock", 0))
        db.catalogue_products.update_one(
            {"_id": product_id},
            {
                "$set": {
                    "stock": new_stock,
                    "isAvailable": bool(res.get("isActive", res.get("is_active", True))) and new_stock > 0,
                    "updatedAt": now,
                }
            },
        )
        return
    res_cat = db.catalogue_products.find_one_and_update(
        {"_id": product_id},
        {"$inc": {"stock": quantity}, "$set": {"updatedAt": now}},
        return_document=ReturnDocument.AFTER,
    )
    if res_cat is not None:
        new_stock = int(res_cat.get("stock", 0))
        db.products.update_one(
            {"_id": product_id},
            {"$set": {"stock": new_stock, "quantity": new_stock, "updated_at": now}},
        )
