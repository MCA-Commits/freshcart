"""Shopping Cart routes."""
from fastapi import APIRouter, Depends
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import cart_controller
from ..middleware.auth import get_current_user
from ..models.schemas import AddCartItemRequest, ApplyCouponRequest, UpdateCartQuantityRequest

router = APIRouter(prefix="/api/cart", tags=["Cart"])


@router.get("")
def get_cart(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.get_cart(current_user, db)


@router.post("/items")
def add_to_cart(
    payload: AddCartItemRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.add_to_cart(payload, current_user, db)


@router.patch("/items/{product_id}")
def update_cart_item_quantity(
    product_id: str,
    payload: UpdateCartQuantityRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.update_cart_item_quantity(product_id, payload, current_user, db)


@router.delete("/items/{product_id}")
def remove_cart_item(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.remove_cart_item(product_id, current_user, db)


@router.delete("")
def clear_cart(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.clear_cart(current_user, db)


@router.get("/coupons")
def get_available_coupons(
    _current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.get_available_coupons(db)


@router.post("/apply-coupon")
def apply_coupon(
    payload: ApplyCouponRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.apply_coupon(payload, current_user, db)


@router.delete("/remove-coupon")
def remove_coupon(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return cart_controller.remove_coupon(current_user, db)
