"""Inventory Management routes (admin role required)."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import inventory_controller
from ..middleware.auth import require_admin
from ..models.inventory_schemas import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    InventoryProductCreate,
    InventoryProductRead,
    InventoryProductUpdate,
    StockAdjustment,
    StockMovementRead,
)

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
    return inventory_controller.list_products(
        database, q, category_id, stock_status, include_archived, limit, offset
    )


@router.post(
    "/products",
    response_model=InventoryProductRead,
    status_code=status.HTTP_201_CREATED,
)
def post_product(payload: InventoryProductCreate, database: Db) -> InventoryProductRead:
    return inventory_controller.create_product(payload, database)


@router.get("/products/{product_id}", response_model=InventoryProductRead)
def get_product(product_id: str, database: Db) -> InventoryProductRead:
    return inventory_controller.get_product(product_id, database)


@router.patch("/products/{product_id}", response_model=InventoryProductRead)
def patch_product(
    product_id: str,
    payload: InventoryProductUpdate,
    database: Db,
) -> InventoryProductRead:
    return inventory_controller.update_product(product_id, payload, database)


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: str, database: Db) -> Response:
    return inventory_controller.archive_product(product_id, database)


@router.get("/categories", response_model=list[CategoryRead])
def get_categories(database: Db) -> list[CategoryRead]:
    return inventory_controller.list_categories(database)


@router.post(
    "/categories",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
)
def post_category(payload: CategoryCreate, database: Db) -> CategoryRead:
    return inventory_controller.create_category(payload, database)


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def patch_category(
    category_id: str,
    payload: CategoryUpdate,
    database: Db,
) -> CategoryRead:
    return inventory_controller.update_category(category_id, payload, database)


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(category_id: str, database: Db) -> Response:
    return inventory_controller.delete_category(category_id, database)


@router.get("/stock/alerts", response_model=list[InventoryProductRead])
def get_low_stock(database: Db) -> list[InventoryProductRead]:
    return inventory_controller.list_low_stock(database)


@router.get("/expiry", response_model=list[InventoryProductRead])
def get_expiring_products(
    database: Db,
    days: int = Query(default=30, ge=0, le=365),
) -> list[InventoryProductRead]:
    return inventory_controller.list_expiring(database, days)


@router.patch("/products/{product_id}/stock", response_model=InventoryProductRead)
def patch_stock(
    product_id: str,
    payload: StockAdjustment,
    database: Db,
) -> InventoryProductRead:
    return inventory_controller.adjust_stock(product_id, payload, database)


@router.get("/stock/history", response_model=list[StockMovementRead])
def get_stock_history(
    database: Db,
    product_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[StockMovementRead]:
    return inventory_controller.list_stock_history(database, product_id, limit, offset)
