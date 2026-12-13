"""Inventory Management REST API under /api/inventory backed by MongoDB."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from pymongo.database import Database

from ..auth import require_admin
from ..database import get_db
from ..schemas_inventory import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    InventoryProductCreate,
    InventoryProductRead,
    InventoryProductUpdate,
    StockAdjustment,
    StockMovementRead,
)
from ..services import inventory_service

router = APIRouter(
    prefix="/api/inventory",
    tags=["Inventory"],
    dependencies=[Depends(require_admin)],
)
Db = Annotated[Database, Depends(get_db)]


@router.get("/products", response_model=list[InventoryProductRead])
def get_products(
    database: Db,
    q: str | None = None,
    category_id: str | None = None,
    stock_status: Literal["in_stock", "low_stock", "out_of_stock"] | None = None,
    include_archived: bool = False,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[InventoryProductRead]:
    return inventory_service.list_products(
        database, q, category_id, stock_status, include_archived, limit, offset
    )


@router.post(
    "/products",
    response_model=InventoryProductRead,
    status_code=status.HTTP_201_CREATED,
)
def post_product(payload: InventoryProductCreate, database: Db) -> InventoryProductRead:
    return inventory_service.create_product(database, payload.model_dump())


@router.get("/products/{product_id}", response_model=InventoryProductRead)
def get_product(product_id: str, database: Db) -> InventoryProductRead:
    return inventory_service.get_product(database, product_id)


@router.patch("/products/{product_id}", response_model=InventoryProductRead)
def patch_product(
    product_id: str,
    payload: InventoryProductUpdate,
    database: Db,
) -> InventoryProductRead:
    return inventory_service.update_product(
        database, product_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: str, database: Db) -> Response:
    inventory_service.archive_product(database, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/categories", response_model=list[CategoryRead])
def get_categories(database: Db) -> list[CategoryRead]:
    return inventory_service.list_categories(database)


@router.post(
    "/categories",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
)
def post_category(payload: CategoryCreate, database: Db) -> CategoryRead:
    return inventory_service.create_category(database, payload.model_dump())


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def patch_category(
    category_id: str,
    payload: CategoryUpdate,
    database: Db,
) -> CategoryRead:
    return inventory_service.update_category(
        database, category_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(category_id: str, database: Db) -> Response:
    inventory_service.delete_category(database, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/stock/alerts", response_model=list[InventoryProductRead])
def get_low_stock(database: Db) -> list[InventoryProductRead]:
    return inventory_service.list_low_stock(database)


@router.get("/expiry", response_model=list[InventoryProductRead])
def get_expiring_products(
    database: Db,
    days: int = Query(default=30, ge=0, le=365),
) -> list[InventoryProductRead]:
    return inventory_service.list_expiring(database, days)


@router.patch("/products/{product_id}/stock", response_model=InventoryProductRead)
def patch_stock(
    product_id: str,
    payload: StockAdjustment,
    database: Db,
) -> InventoryProductRead:
    return inventory_service.adjust_stock(
        database, product_id, payload.quantity_change, payload.reason
    )


@router.get("/stock/history", response_model=list[StockMovementRead])
def get_stock_history(
    database: Db,
    product_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[StockMovementRead]:
    return inventory_service.list_stock_history(database, product_id, limit, offset)
