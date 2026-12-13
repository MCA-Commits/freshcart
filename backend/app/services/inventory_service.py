"""Inventory Management service backed by MongoDB and synced with the store catalogue."""
import re
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Any

from bson import ObjectId
from bson.decimal128 import Decimal128
from bson.errors import InvalidId
from fastapi import HTTPException, status
from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _object_id(value: str, resource: str) -> ObjectId:
    try:
        return ObjectId(value)
    except InvalidId as error:
        raise HTTPException(status_code=404, detail=f"{resource} not found") from error


def _to_decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal128):
        return value.to_decimal()
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value or 0))


def _to_date_iso(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value)[:10]


def product_to_document(values: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    document = values.copy()
    document["image"] = document.get("image_url") or ""
    document["category_id"] = (
        ObjectId(document["category_id"]) if document.get("category_id") else None
    )
    document["price"] = Decimal128(str(document["price"]))
    document["expiry_date"] = _to_date_iso(document.get("expiry_date"))
    document["is_active"] = True
    document["created_at"] = now
    document["updated_at"] = now
    return document


def product_to_response(document: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    return {
        "id": str(document["_id"]),
        "sku": document.get("sku", ""),
        "name": document.get("name") or document.get("productName") or "Product",
        "description": document.get("description", ""),
        "image_url": (
            document.get("image_url")
            if "image_url" in document
            else document.get("image")
        ),
        "category_id": str(document["category_id"]) if document.get("category_id") else None,
        "price": _to_decimal(document.get("price", 0)),
        "quantity": int(document.get("quantity", document.get("stock", 0))),
        "low_stock_threshold": int(document.get("low_stock_threshold", document.get("lowStockThreshold", 5))),
        "expiry_date": _to_date_iso(document.get("expiry_date") or document.get("expiryDate")),
        "is_active": bool(document.get("is_active", document.get("isActive", True))),
        "created_at": document.get("created_at") or document.get("createdAt") or now,
        "updated_at": document.get("updated_at") or document.get("updatedAt") or now,
    }


def category_to_response(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(document["_id"]),
        "name": document["name"],
        "description": document.get("description", ""),
        "is_active": document.get("is_active", True),
        "created_at": document.get("created_at") or utc_now(),
    }


def movement_to_response(document: dict[str, Any]) -> dict[str, Any]:
    product_id = document.get("product_id") or document.get("productId")
    return {
        "id": str(document["_id"]),
        "product_id": str(product_id) if product_id else None,
        "product_name": document.get("product_name") or document.get("productName") or "Product",
        "quantity_change": int(document.get("quantity_change", 0)),
        "reason": document.get("reason", ""),
        "actor": document.get("actor", "inventory-admin"),
        "created_at": document.get("created_at") or utc_now(),
    }


def _category_id_exists(database: Database[dict[str, Any]], category_id: str | None) -> ObjectId | None:
    if category_id is None:
        return None
    object_id = _object_id(category_id, "Category")
    if database.categories.find_one({"_id": object_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return object_id


def _sync_product_to_catalogue(database: Database[dict[str, Any]], product_doc: dict[str, Any]) -> None:
    """Keep catalogue_products aligned when inventory creates/updates/archives/restocks a product."""
    cat_name = "Pantry"
    if product_doc.get("category_id"):
        cat = database.categories.find_one({"_id": product_doc["category_id"]})
        if cat:
            cat_name = cat["name"]

    expiry_iso = _to_date_iso(product_doc.get("expiry_date"))
    expiry_dt = (
        datetime.combine(date.fromisoformat(expiry_iso), time.min, tzinfo=timezone.utc)
        if expiry_iso
        else None
    )
    qty = int(product_doc.get("quantity", 0))
    is_active = bool(product_doc.get("is_active", True))
    price_float = float(_to_decimal(product_doc.get("price", 0)))
    image = (
        product_doc.get("image_url")
        if "image_url" in product_doc
        else product_doc.get("image", "")
    )
    if not image:
        image = f"https://placehold.co/400x300?text={product_doc['name'].replace(' ', '+')}"
    existing_cat = database.catalogue_products.find_one(
        {"$or": [{"_id": product_doc["_id"]}, {"sku": product_doc["sku"]}]}
    )
    update_fields = {
        "sku": product_doc["sku"],
        "productName": product_doc["name"],
        "name": product_doc["name"],
        "category": cat_name,
        "description": product_doc.get("description", ""),
        "image": image,
        "price": price_float,
        "stock": qty,
        "lowStockThreshold": int(product_doc.get("low_stock_threshold", 5)),
        "expiryDate": expiry_dt,
        "isActive": is_active,
        "isAvailable": is_active and qty > 0,
        "updatedAt": utc_now(),
    }
    if existing_cat:
        database.catalogue_products.update_one(
            {"_id": existing_cat["_id"]},
            {"$set": update_fields},
        )
    else:
        database.catalogue_products.insert_one(
            {
                "_id": product_doc["_id"],
                **update_fields,
                "unit": product_doc.get("unit", "1 unit"),
                "createdAt": product_doc.get("created_at") or utc_now(),
            }
        )


def sync_catalogue_to_inventory(database: Database[dict[str, Any]]) -> None:
    """Populate db.products and db.categories from catalogue_products so Inventory & Store share items."""
    now = utc_now()
    categories_by_name: dict[str, ObjectId] = {}
    for cat in database.categories.find():
        categories_by_name[cat["name"].casefold()] = cat["_id"]

    for item in database.catalogue_products.find():
        sku = str(item.get("sku") or f"FC-{str(item['_id'])[-6:].upper()}").upper()
        cat_name = str(item.get("category") or "Pantry").strip()
        cat_id = categories_by_name.get(cat_name.casefold())
        if cat_id is None:
            cat_id = database.categories.insert_one(
                {"name": cat_name, "description": f"{cat_name} groceries", "is_active": True, "created_at": now}
            ).inserted_id
            categories_by_name[cat_name.casefold()] = cat_id

        existing = database.products.find_one({"$or": [{"_id": item["_id"]}, {"sku": sku}]})
        if existing:
            continue

        qty = int(item.get("stock", 0))
        expiry_iso = _to_date_iso(item.get("expiryDate"))
        movements = []
        if qty > 0:
            movements.append(
                {
                    "_id": ObjectId(),
                    "product_id": item["_id"],
                    "product_name": item.get("productName") or item.get("name") or "Product",
                    "quantity_change": qty,
                    "reason": "Initial catalogue stock",
                    "actor": "system",
                    "created_at": item.get("createdAt") or now,
                }
            )
        database.products.insert_one(
            {
                "_id": item["_id"],
                "sku": sku,
                "name": item.get("productName") or item.get("name") or "Product",
                "description": item.get("description", ""),
                "category_id": cat_id,
                "category": cat_name,
                "price": Decimal128(str(item.get("price", 0))),
                "quantity": qty,
                "stock": qty,
                "unit": item.get("unit", "1 unit"),
                "image": item.get("image", ""),
                "image_url": item.get("image") or None,
                "low_stock_threshold": int(item.get("lowStockThreshold", 5)),
                "expiry_date": expiry_iso,
                "is_active": bool(item.get("isActive", True)),
                "created_at": item.get("createdAt") or now,
                "updated_at": now,
                "stock_movements": movements,
            }
        )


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
        query["is_active"] = {"$ne": False}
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
    if database.products.find_one({"sku": values["sku"]}, {"_id": 1}) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists",
        )
    document = product_to_document(values)
    category_id = document.get("category_id")
    if category_id is not None and database.categories.find_one({"_id": category_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")

    product_id = ObjectId()
    document["_id"] = product_id
    document["stock"] = document["quantity"]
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
    _sync_product_to_catalogue(database, document)
    return get_product(database, str(product_id))


def update_product(
    database: Database[dict[str, Any]],
    product_id: str,
    values: dict[str, Any],
) -> dict[str, Any]:
    object_id = _object_id(product_id, "Product")
    changes = values.copy()
    if "sku" in changes and changes["sku"] is not None:
        clash = database.products.find_one({"sku": changes["sku"], "_id": {"$ne": object_id}}, {"_id": 1})
        if clash is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A product with this SKU already exists")
    if "category_id" in changes:
        changes["category_id"] = _category_id_exists(database, changes["category_id"])
    if "price" in changes and changes["price"] is not None:
        changes["price"] = Decimal128(str(changes["price"]))
    if "image_url" in changes:
        changes["image"] = changes["image_url"] or ""
    if "expiry_date" in changes and changes["expiry_date"] is not None:
        changes["expiry_date"] = changes["expiry_date"].isoformat()
    for field, value in changes.items():
        if value is None and field not in {"category_id", "expiry_date", "image_url"}:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    changes["updated_at"] = utc_now()

    document = database.products.find_one_and_update(
        {"_id": object_id},
        {"$set": changes},
        return_document=ReturnDocument.AFTER,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Product not found")
    _sync_product_to_catalogue(database, document)
    return product_to_response(document)


def archive_product(database: Database[dict[str, Any]], product_id: str) -> None:
    object_id = _object_id(product_id, "Product")
    document = database.products.find_one_and_update(
        {"_id": object_id},
        {"$set": {"is_active": False, "updated_at": utc_now()}},
        return_document=ReturnDocument.AFTER,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Product not found")
    _sync_product_to_catalogue(database, document)


def list_categories(database: Database[dict[str, Any]]) -> list[dict[str, Any]]:
    documents = database.categories.find().sort([("name", 1), ("_id", 1)])
    return [category_to_response(document) for document in documents]


def create_category(database: Database[dict[str, Any]], values: dict[str, Any]) -> dict[str, Any]:
    if database.categories.find_one({"name": values["name"]}, {"_id": 1}) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        )
    document = {**values, "is_active": True, "created_at": utc_now()}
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
    object_id = _object_id(category_id, "Category")
    changes = values.copy()
    for field, value in changes.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
    if "name" in changes:
        clash = database.categories.find_one({"name": changes["name"], "_id": {"$ne": object_id}}, {"_id": 1})
        if clash is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A category with this name already exists")
    if not changes:
        document = database.categories.find_one({"_id": object_id})
        if document is None:
            raise HTTPException(status_code=404, detail="Category not found")
        return category_to_response(document)

    document = database.categories.find_one_and_update(
        {"_id": object_id},
        {"$set": changes},
        return_document=ReturnDocument.AFTER,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category_to_response(document)


def delete_category(database: Database[dict[str, Any]], category_id: str) -> None:
    object_id = _object_id(category_id, "Category")
    if database.categories.find_one({"_id": object_id}, {"_id": 1}) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    if database.products.find_one({"category_id": object_id}, {"_id": 1}) is not None:
        raise HTTPException(
            status_code=409, detail="Move or archive products in this category first"
        )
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

    current_qty = int(current.get("quantity", 0))
    new_quantity = current_qty + quantity_change
    if new_quantity < 0:
        raise HTTPException(
            status_code=409, detail="Stock adjustment cannot make quantity negative"
        )

    movement = {
        "_id": ObjectId(),
        "product_id": object_id,
        "product_name": current.get("name", "Product"),
        "quantity_change": quantity_change,
        "reason": reason,
        "actor": "inventory-admin",
        "created_at": utc_now(),
    }
    updated = database.products.find_one_and_update(
        {"_id": object_id, "quantity": current_qty},
        {
            "$set": {
                "quantity": new_quantity,
                "stock": new_quantity,
                "updated_at": utc_now(),
            },
            "$push": {"stock_movements": movement},
        },
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise HTTPException(
            status_code=409, detail="Stock changed concurrently; retry the adjustment"
        )
    _sync_product_to_catalogue(database, updated)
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
