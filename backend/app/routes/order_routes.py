"""Order & Delivery Tracking routes."""
from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import order_controller
from ..middleware.auth import get_current_user
from ..models.schemas import CancelOrderRequest, UpdateOrderStatusRequest

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.get("/my-orders")
def get_my_orders(
    status: str | None = None,
    orderId: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.get_my_orders(status, orderId, page, limit, current_user, db)


@router.get("/history")
def get_order_history(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.get_order_history(page, limit, current_user, db)


@router.get("/{order_id}/track")
def track_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.track_order(order_id, current_user, db)


@router.get("/{order_id}")
def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.get_order(order_id, current_user, db)


@router.patch("/{order_id}/cancel")
def cancel_order(
    order_id: str,
    payload: CancelOrderRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.cancel_order(order_id, payload, current_user, db)


@router.patch("/{order_id}/status")
def update_order_status(
    order_id: str,
    payload: UpdateOrderStatusRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return order_controller.update_order_status(order_id, payload, current_user, db)
