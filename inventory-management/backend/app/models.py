from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from bson import ObjectId
from bson.decimal128 import Decimal128


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def product_to_document(values: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    document = values.copy()
    document["category_id"] = (
        ObjectId(document["category_id"]) if document.get("category_id") else None
    )
    document["price"] = Decimal128(str(document["price"]))
    expiry_date = document.get("expiry_date")
    document["expiry_date"] = (
        expiry_date.isoformat() if isinstance(expiry_date, date) else expiry_date
    )
    document["is_active"] = True
    document["created_at"] = now
    document["updated_at"] = now
    return document


def product_to_response(document: dict[str, Any]) -> dict[str, Any]:
    price = document["price"]
    if isinstance(price, Decimal128):
        price = price.to_decimal()
    elif not isinstance(price, Decimal):
        price = Decimal(str(price))

    return {
        "id": str(document["_id"]),
        "sku": document["sku"],
        "name": document["name"],
        "description": document.get("description", ""),
        "category_id": (
            str(document["category_id"]) if document.get("category_id") else None
        ),
        "price": price,
        "quantity": document.get("quantity", 0),
        "low_stock_threshold": document.get("low_stock_threshold", 5),
        "expiry_date": document.get("expiry_date"),
        "is_active": document.get("is_active", True),
        "created_at": document["created_at"],
        "updated_at": document["updated_at"],
    }


def category_to_response(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(document["_id"]),
        "name": document["name"],
        "description": document.get("description", ""),
        "is_active": document.get("is_active", True),
        "created_at": document["created_at"],
    }


def movement_to_response(document: dict[str, Any]) -> dict[str, Any]:
    product_id = document.get("product_id")
    return {
        "id": str(document["_id"]),
        "product_id": str(product_id) if product_id else None,
        "product_name": document["product_name"],
        "quantity_change": document["quantity_change"],
        "reason": document["reason"],
        "actor": document.get("actor", "inventory-admin"),
        "created_at": document["created_at"],
    }
