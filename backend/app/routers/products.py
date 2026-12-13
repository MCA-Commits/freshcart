from datetime import date, datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError, PyMongoError

from ..catalogue_db import get_products_collection
from ..schemas import ProductCreateRequest, ProductUpdateRequest
from ..services.inventory_stock import apply_inventory_stock

router = APIRouter(
    prefix="/api/catalogue/products",
    tags=["Product Catalogue"],
)

SORTS = {
    "price-asc": lambda product: product["price"],
    "price-desc": lambda product: product["price"],
    "name-asc": lambda product: product["productName"].casefold(),
    "name-desc": lambda product: product["productName"].casefold(),
    "latest": lambda product: product["createdAt"],
}


def _serialize_product(product: dict) -> dict:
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
        expiry_day = expiry.date() if isinstance(expiry, datetime) else date.fromisoformat(str(expiry)[:10])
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


def _sort_products(products: list[dict], sort: str) -> list[dict]:
    return sorted(
        products,
        key=SORTS[sort],
        reverse=sort in {"price-desc", "name-desc", "latest"},
    )


def _load_products(collection: Collection) -> list[dict]:
    try:
        products = list(collection.find({}))
        return apply_inventory_stock(products)
    except HTTPException:
        raise
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc


def _validate_filters(
    min_price: float | None,
    max_price: float | None,
    availability: str | None,
    sort: str,
) -> None:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="Minimum price cannot exceed maximum price.")
    if availability not in (None, "", "available", "unavailable"):
        raise HTTPException(
            status_code=400,
            detail="Availability must be available or unavailable.",
        )
    if sort not in SORTS:
        raise HTTPException(status_code=400, detail="Unsupported sort option.")


def _filtered_products(collection: Collection, query: dict) -> list[dict]:
    products = [_serialize_product(product) for product in _load_products(collection)]
    return _sort_products(
        [product for product in products if _matches_filters(product, query)],
        query["sort"],
    )


def _parse_product_id(product_id: str) -> ObjectId:
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="Invalid product ID.")
    return ObjectId(product_id)


@router.get("")
def list_products(
    q: str | None = None,
    search: str | None = None,
    category: str | None = None,
    min_price: float | None = Query(default=None, alias="minPrice", ge=0),
    max_price: float | None = Query(default=None, alias="maxPrice", ge=0),
    availability: str | None = None,
    sort: str = "latest",
    collection: Collection = Depends(get_products_collection),
):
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


@router.get("/search")
def search_products(
    q: str | None = None,
    query: str | None = None,
    collection: Collection = Depends(get_products_collection),
):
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


@router.get("/category/{category}")
def get_products_by_category(
    category: str,
    collection: Collection = Depends(get_products_collection),
):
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


@router.get("/{product_id}")
def get_product(
    product_id: str,
    collection: Collection = Depends(get_products_collection),
):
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
    enriched = apply_inventory_stock([product])[0]
    return _serialize_product(enriched)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreateRequest,
    collection: Collection = Depends(get_products_collection),
):
    product = payload.model_dump(exclude_none=True)
    product["createdAt"] = datetime.now(timezone.utc)
    try:
        result = collection.insert_one(product)
        product["_id"] = result.inserted_id
        return _serialize_product(apply_inventory_stock([product])[0])
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="A product with this SKU already exists.") from exc
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc


@router.put("/{product_id}")
def update_product(
    product_id: str,
    payload: ProductUpdateRequest,
    collection: Collection = Depends(get_products_collection),
):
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
    return _serialize_product(apply_inventory_stock([product])[0])


@router.delete("/{product_id}")
def delete_product(
    product_id: str,
    collection: Collection = Depends(get_products_collection),
):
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
