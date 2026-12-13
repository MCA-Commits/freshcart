"""Product Catalogue & Search routes."""
from fastapi import APIRouter, Depends, Query, status
from pymongo.collection import Collection

from ..controllers import product_controller
from ..models.product_model import get_products_collection
from ..models.schemas import ProductCreateRequest, ProductUpdateRequest

router = APIRouter(prefix="/api/catalogue/products", tags=["Product Catalogue"])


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
    return product_controller.list_products(
        collection, q, search, category, min_price, max_price, availability, sort
    )


@router.get("/search")
def search_products(
    q: str | None = None,
    query: str | None = None,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.search_products(collection, q, query)


@router.get("/category/{category}")
def get_products_by_category(
    category: str,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.list_by_category(collection, category)


@router.get("/{product_id}")
def get_product(
    product_id: str,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.get_product(collection, product_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreateRequest,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.create_product(collection, payload)


@router.put("/{product_id}")
def update_product(
    product_id: str,
    payload: ProductUpdateRequest,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.update_product(collection, product_id, payload)


@router.delete("/{product_id}")
def delete_product(
    product_id: str,
    collection: Collection = Depends(get_products_collection),
):
    return product_controller.delete_product(collection, product_id)
