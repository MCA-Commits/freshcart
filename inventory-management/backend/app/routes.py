from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from pymongo.database import Database

from app import services
from app.database import get_db
from app.schemas import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    ProductCreate,
    ProductRead,
    ProductUpdate,
    StockAdjustment,
    StockMovementRead,
)


router = APIRouter(prefix="/api/inventory", tags=["inventory"])
Db = Annotated[Database, Depends(get_db)]


@router.get("/products", response_model=list[ProductRead])
def get_products(
    database: Db,
    q: str | None = None,
    category_id: str | None = None,
    stock_status: Literal["in_stock", "low_stock", "out_of_stock"] | None = None,
    include_archived: bool = False,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[ProductRead]:
    return services.list_products(database, q, category_id, stock_status, include_archived, limit, offset)


@router.post("/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def post_product(payload: ProductCreate, database: Db) -> ProductRead:
    return services.create_product(database, payload.model_dump())


@router.get("/products/{product_id}", response_model=ProductRead)
def get_product(product_id: str, database: Db) -> ProductRead:
    return services.get_product(database, product_id)


@router.patch("/products/{product_id}", response_model=ProductRead)
def patch_product(
    product_id: str,
    payload: ProductUpdate,
    database: Db,
) -> ProductRead:
    return services.update_product(database, product_id, payload.model_dump(exclude_unset=True))


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: str, database: Db) -> Response:
    services.archive_product(database, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/categories", response_model=list[CategoryRead])
def get_categories(database: Db) -> list[CategoryRead]:
    return services.list_categories(database)


@router.post("/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def post_category(payload: CategoryCreate, database: Db) -> CategoryRead:
    return services.create_category(database, payload.model_dump())


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def patch_category(
    category_id: str,
    payload: CategoryUpdate,
    database: Db,
) -> CategoryRead:
    return services.update_category(
        database,
        category_id,
        payload.model_dump(exclude_unset=True),
    )


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(category_id: str, database: Db) -> Response:
    services.delete_category(database, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/stock/alerts", response_model=list[ProductRead])
def get_low_stock(database: Db) -> list[ProductRead]:
    return services.list_low_stock(database)


@router.get("/expiry", response_model=list[ProductRead])
def get_expiring_products(
    database: Db,
    days: int = Query(default=30, ge=0, le=365),
) -> list[ProductRead]:
    return services.list_expiring(database, days)


@router.patch("/products/{product_id}/stock", response_model=ProductRead)
def patch_stock(
    product_id: str,
    payload: StockAdjustment,
    database: Db,
) -> ProductRead:
    return services.adjust_stock(
        database,
        product_id,
        payload.quantity_change,
        payload.reason,
    )


@router.get("/stock/history", response_model=list[StockMovementRead])
def get_stock_history(
    database: Db,
    product_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[StockMovementRead]:
    return services.list_stock_history(database, product_id, limit, offset)
