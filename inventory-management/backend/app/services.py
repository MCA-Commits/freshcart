import re
from datetime import date, timedelta
from typing import Any

from bson import ObjectId
from bson.decimal128 import Decimal128
from bson.errors import InvalidId
from fastapi import HTTPException, status
from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.models import (
    category_to_response,
    movement_to_response,
    product_to_document,
    product_to_response,
    utc_now,
)


def _object_id(value: str, resource: str) -> ObjectId:
    try:
        return ObjectId(value)
    except InvalidId as error:
        raise HTTPException(status_code=404, detail=f"{resource} not found") from error


def _category_id_exists(database: Database[dict[str, Any]], category_id: str | None) -> ObjectId | None:
    if category_id is None:
        return None
    object_id = _object_id(category_id, "Category")
    if database.categories.find_one({"_id": object_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return object_id


def list_products(
    database: Database[dict[str, Any]],
    q: str | None,
    category_id: str | None,
    stock_status: str | None,
    include_archived: bool,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    query: dict[str, Any] = {}
    if not include_archived:
        query["is_active"] = True
    if q and q.strip():
        pattern = re.escape(q.strip())
        query["$or"] = [
            {"name": {"$regex": pattern, "$options": "i"}},
            {"sku": {"$regex": pattern, "$options": "i"}},
        ]
    if category_id is not None:
        query["category_id"] = _object_id(category_id, "Category")
    if stock_status == "out_of_stock":
        query["quantity"] = 0
    elif stock_status == "low_stock":
        query["$expr"] = {
            "$and": [
                {"$gt": ["$quantity", 0]},
                {"$lte": ["$quantity", "$low_stock_threshold"]},
            ]
        }
    elif stock_status == "in_stock":
        query["quantity"] = {"$gt": 0}

    documents = (
        database.products.find(query)
        .sort([("name", 1), ("_id", 1)])
        .skip(offset)
        .limit(limit)
    )
    return [product_to_response(document) for document in documents]


def get_product(database: Database[dict[str, Any]], product_id: str) -> dict[str, Any]:
    document = database.products.find_one({"_id": _object_id(product_id, "Product")})
    if document is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product_to_response(document)


def create_product(database: Database[dict[str, Any]], values: dict[str, Any]) -> dict[str, Any]:
    document = product_to_document(values)
    category_id = document.get("category_id")
    if category_id is not None and database.categories.find_one({"_id": category_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")

    product_id = ObjectId()
    document["_id"] = product_id
    document["stock_movements"] = []
    if document["quantity"] > 0:
        document["stock_movements"].append(
            {
                "_id": ObjectId(),
                "product_id": product_id,
                "product_name": document["name"],
                "quantity_change": document["quantity"],
                "reason": "Initial stock",
                "actor": "inventory-admin",
                "created_at": utc_now(),
            }
        )
    try:
        database.products.insert_one(document)
    except DuplicateKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists",
        ) from error
    return get_product(database, str(product_id))


def update_product(
    database: Database[dict[str, Any]],
    product_id: str,
    values: dict[str, Any],
) -> dict[str, Any]:
    object_id = _object_id(product_id, "Product")
    changes = values.copy()
    if "category_id" in changes:
        changes["category_id"] = _category_id_exists(database, changes["category_id"])
    if "price" in changes and changes["price"] is not None:
        changes["price"] = Decimal128(str(changes["price"]))
    if "expiry_date" in changes and changes["expiry_date"] is not None:
        changes["expiry_date"] = changes["expiry_date"].isoformat()
    for field, value in changes.items():
        if value is None and field not in {"category_id", "expiry_date"}:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    changes["updated_at"] = utc_now()

    try:
        document = database.products.find_one_and_update(
            {"_id": object_id},
            {"$set": changes},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists",
        ) from error
    if document is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product_to_response(document)


def archive_product(database: Database[dict[str, Any]], product_id: str) -> None:
    result = database.products.update_one(
        {"_id": _object_id(product_id, "Product")},
        {"$set": {"is_active": False, "updated_at": utc_now()}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")


def list_categories(database: Database[dict[str, Any]]) -> list[dict[str, Any]]:
    documents = database.categories.find().sort([("name", 1), ("_id", 1)])
    return [category_to_response(document) for document in documents]


def create_category(database: Database[dict[str, Any]], values: dict[str, Any]) -> dict[str, Any]:
    document = {
        **values,
        "is_active": True,
        "created_at": utc_now(),
    }
    try:
        result = database.categories.insert_one(document)
    except DuplicateKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        ) from error
    document["_id"] = result.inserted_id
    return category_to_response(document)


def update_category(
    database: Database[dict[str, Any]],
    category_id: str,
    values: dict[str, Any],
) -> dict[str, Any]:
    changes = values.copy()
    for field, value in changes.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    if not changes:
        document = database.categories.find_one({"_id": _object_id(category_id, "Category")})
        if document is None:
            raise HTTPException(status_code=404, detail="Category not found")
        return category_to_response(document)

    try:
        document = database.categories.find_one_and_update(
            {"_id": _object_id(category_id, "Category")},
            {"$set": changes},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        ) from error
    if document is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category_to_response(document)


def delete_category(database: Database[dict[str, Any]], category_id: str) -> None:
    object_id = _object_id(category_id, "Category")
    if database.categories.find_one({"_id": object_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    if database.products.find_one({"category_id": object_id}, {"_id": 1}) is not None:
        raise HTTPException(status_code=409, detail="Move or archive products in this category first")
    database.categories.delete_one({"_id": object_id})


def list_low_stock(database: Database[dict[str, Any]]) -> list[dict[str, Any]]:
    query = {
        "is_active": True,
        "$expr": {"$lte": ["$quantity", "$low_stock_threshold"]},
        "$or": [
            {"expiry_date": None},
            {"expiry_date": {"$gte": date.today().isoformat()}},
        ],
    }
    documents = database.products.find(query).sort([("quantity", 1), ("name", 1)])
    return [product_to_response(document) for document in documents]


def list_expiring(database: Database[dict[str, Any]], days: int) -> list[dict[str, Any]]:
    cutoff = (date.today() + timedelta(days=days)).isoformat()
    query = {
        "is_active": True,
        "expiry_date": {"$ne": None, "$lte": cutoff},
    }
    documents = database.products.find(query).sort([("expiry_date", 1), ("name", 1)])
    return [product_to_response(document) for document in documents]


def adjust_stock(
    database: Database[dict[str, Any]],
    product_id: str,
    quantity_change: int,
    reason: str,
) -> dict[str, Any]:
    object_id = _object_id(product_id, "Product")
    current = database.products.find_one({"_id": object_id})
    if current is None:
        raise HTTPException(status_code=404, detail="Product not found")

    new_quantity = current["quantity"] + quantity_change
    if new_quantity < 0:
        raise HTTPException(status_code=409, detail="Stock adjustment cannot make quantity negative")

    movement = {
        "_id": ObjectId(),
        "product_id": object_id,
        "product_name": current["name"],
        "quantity_change": quantity_change,
        "reason": reason,
        "actor": "inventory-admin",
        "created_at": utc_now(),
    }
    updated = database.products.find_one_and_update(
        {"_id": object_id, "quantity": current["quantity"]},
        {
            "$set": {"quantity": new_quantity, "updated_at": utc_now()},
            "$push": {"stock_movements": movement},
        },
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise HTTPException(status_code=409, detail="Stock changed concurrently; retry the adjustment")
    return product_to_response(updated)


def list_stock_history(
    database: Database[dict[str, Any]],
    product_id: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    pipeline: list[dict[str, Any]] = []
    if product_id is not None:
        pipeline.append({"$match": {"_id": _object_id(product_id, "Product")}})
    pipeline.extend(
        [
            {"$unwind": "$stock_movements"},
            {"$replaceRoot": {"newRoot": "$stock_movements"}},
            {"$sort": {"created_at": -1, "_id": -1}},
            {"$skip": offset},
            {"$limit": limit},
        ]
    )
    documents = database.products.aggregate(pipeline)
    return [movement_to_response(document) for document in documents]
