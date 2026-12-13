"""Inventory Management controller."""
from fastapi import Response, status
from pymongo.database import Database

from ..models.inventory_schemas import (
    CategoryCreate,
    CategoryUpdate,
    InventoryProductCreate,
    InventoryProductUpdate,
    StockAdjustment,
)
from ..services import inventory_service


def list_products(database: Database, q: str | None, category_id: str | None, stock_status: str | None, include_archived: bool, limit: int, offset: int):
    return inventory_service.list_products(
        database, q, category_id, stock_status, include_archived, limit, offset
    )


def create_product(payload: InventoryProductCreate, database: Database):
    return inventory_service.create_product(database, payload.model_dump())


def get_product(product_id: str, database: Database):
    return inventory_service.get_product(database, product_id)


def update_product(product_id: str, payload: InventoryProductUpdate, database: Database):
    return inventory_service.update_product(
        database, product_id, payload.model_dump(exclude_unset=True)
    )


def archive_product(product_id: str, database: Database) -> Response:
    inventory_service.archive_product(database, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def list_categories(database: Database):
    return inventory_service.list_categories(database)


def create_category(payload: CategoryCreate, database: Database):
    return inventory_service.create_category(database, payload.model_dump())


def update_category(category_id: str, payload: CategoryUpdate, database: Database):
    return inventory_service.update_category(
        database, category_id, payload.model_dump(exclude_unset=True)
    )


def delete_category(category_id: str, database: Database) -> Response:
    inventory_service.delete_category(database, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def list_low_stock(database: Database):
    return inventory_service.list_low_stock(database)


def list_expiring(database: Database, days: int):
    return inventory_service.list_expiring(database, days)


def adjust_stock(product_id: str, payload: StockAdjustment, database: Database):
    return inventory_service.adjust_stock(
        database, product_id, payload.quantity_change, payload.reason
    )


def list_stock_history(database: Database, product_id: str | None, limit: int, offset: int):
    return inventory_service.list_stock_history(database, product_id, limit, offset)
