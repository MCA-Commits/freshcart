"""Product Catalogue controller."""
from datetime import date, datetime, timezone

from bson import ObjectId
from fastapi import HTTPException
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError, PyMongoError

from ..models.schemas import ProductCreateRequest, ProductUpdateRequest
from ..services.inventory_stock import apply_inventory_stock

SORTS = {
    "price-asc": lambda product: product["price"],
    "price-desc": lambda product: product["price"],
    "name-asc": lambda product: product["productName"].casefold(),
    "name-desc": lambda product: product["productName"].casefold(),
    "latest": lambda product: product["createdAt"],
}


def serialize_product(product: dict) -> dict:
    serialized = dict(product)
    product_id = str(serialized.pop("_id"))
    serialized["_id"] = product_id
    serialized["id"] = product_id
    created_at = serialized.get("createdAt")
    if isinstance(created_at, datetime):
        serialized["createdAt"] = created_at.isoformat()
    elif created_at is None:
        serialized["createdAt"] = ""
    expiry_date = serialized.get("expiryDate")
    if isinstance(expiry_date, datetime):
        serialized["expiryDate"] = expiry_date.isoformat()

    expiry = serialized.get("expiryDate")
    expired = False
    if expiry:
        expiry_day = (
            expiry.date()
            if isinstance(expiry, datetime)
            else date.fromisoformat(str(expiry)[:10])
        )
        expired = expiry_day < datetime.now(timezone.utc).date()

    serialized["lowStockThreshold"] = serialized.get("lowStockThreshold", 5)
    serialized["isActive"] = serialized.get("isActive", True)
    serialized["unit"] = serialized.get("unit", "1 unit")
    serialized["isAvailable"] = (
        serialized["isActive"] and serialized.get("stock", 0) > 0 and not expired
    )
    return serialized


def _matches_filters(product: dict, query: dict) -> bool:
    if product.get("isActive", True) is False:
        return False
    term = (query.get("q") or query.get("search") or "").strip().casefold()
    if term and term not in product["productName"].casefold() and term not in product["category"].casefold():
        return False
    category = query.get("category")
    if category and product["category"].casefold() != category.casefold():
        return False
    if query.get("minPrice") is not None and product["price"] < query["minPrice"]:
        return False
    if query.get("maxPrice") is not None and product["price"] > query["maxPrice"]:
        return False
    if query.get("availability") == "available" and not product["isAvailable"]:
        return False
    if query.get("availability") == "unavailable" and product["isAvailable"]:
        return False
    return True


def _load_products(collection: Collection) -> list[dict]:
    try:
        return apply_inventory_stock(list(collection.find({})))
    except HTTPException:
        raise
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc


def _validate_filters(min_price: float | None, max_price: float | None, availability: str | None, sort: str) -> None:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="Minimum price cannot exceed maximum price.")
    if availability not in (None, "", "available", "unavailable"):
        raise HTTPException(status_code=400, detail="Availability must be available or unavailable.")
    if sort not in SORTS:
        raise HTTPException(status_code=400, detail="Unsupported sort option.")


def _filtered_products(collection: Collection, query: dict) -> list[dict]:
    products = [serialize_product(product) for product in _load_products(collection)]
    return sorted(
        [product for product in products if _matches_filters(product, query)],
        key=SORTS[query["sort"]],
        reverse=query["sort"] in {"price-desc", "name-desc", "latest"},
    )


def _parse_product_id(product_id: str) -> ObjectId:
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="Invalid product ID.")
    return ObjectId(product_id)


def list_products(
    collection: Collection,
    q: str | None = None,
    search: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    availability: str | None = None,
    sort: str = "latest",
) -> list[dict]:
    _validate_filters(min_price, max_price, availability, sort)
    return _filtered_products(
        collection,
        {
            "q": q,
            "search": search,
            "category": category,
            "minPrice": min_price,
            "maxPrice": max_price,
            "availability": availability,
            "sort": sort,
        },
    )


def search_products(collection: Collection, q: str | None, query: str | None) -> list[dict]:
    term = (q or query or "").strip()
    if not term:
        raise HTTPException(status_code=400, detail="Provide a search term in q or query.")
    return _filtered_products(
        collection,
        {
            "q": term,
            "search": None,
            "category": None,
            "minPrice": None,
            "maxPrice": None,
            "availability": None,
            "sort": "name-asc",
        },
    )


def list_by_category(collection: Collection, category: str) -> list[dict]:
    return _filtered_products(
        collection,
        {
            "q": None,
            "search": None,
            "category": category,
            "minPrice": None,
            "maxPrice": None,
            "availability": None,
            "sort": "name-asc",
        },
    )


def get_product(collection: Collection, product_id: str) -> dict:
    object_id = _parse_product_id(product_id)
    try:
        product = collection.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    return serialize_product(apply_inventory_stock([product])[0])


def create_product(collection: Collection, payload: ProductCreateRequest) -> dict:
    product = payload.model_dump(exclude_none=True)
    product["createdAt"] = datetime.now(timezone.utc)
    try:
        result = collection.insert_one(product)
        product["_id"] = result.inserted_id
        return serialize_product(apply_inventory_stock([product])[0])
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="A product with this SKU already exists.") from exc
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc


def update_product(collection: Collection, product_id: str, payload: ProductUpdateRequest) -> dict:
    object_id = _parse_product_id(product_id)
    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="Provide at least one product field to update.")
    try:
        result = collection.update_one({"_id": object_id}, {"$set": updates})
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Product not found.")
        product = collection.find_one({"_id": object_id})
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found.")
    except HTTPException:
        raise
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="A product with this SKU already exists.") from exc
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc
    return serialize_product(apply_inventory_stock([product])[0])


def delete_product(collection: Collection, product_id: str) -> dict:
    object_id = _parse_product_id(product_id)
    try:
        result = collection.delete_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found.")
    return {"message": "Product deleted successfully."}
