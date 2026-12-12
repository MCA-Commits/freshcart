from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import CartItem, Coupon, Product, User
from ..schemas import AddCartItemRequest, ApplyCouponRequest, UpdateCartQuantityRequest
from ..services.pricing_service import (
    get_or_create_cart,
    sync_and_format_cart,
    validate_and_compute_coupon,
)

router = APIRouter(prefix="/api/cart", tags=["Cart"])


@router.get("")
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user.id)
    return {"success": True, "cart": sync_and_format_cart(db, cart, current_user.id)}


@router.post("/items")
def add_to_cart(
    payload: AddCartItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.quantity < 1:
        raise HTTPException(
            status_code=400, detail="Quantity must be a whole number of at least 1."
        )

    product = db.query(Product).filter(Product.id == payload.productId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    if not product.is_available or product.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"{product.name} is currently out of stock or unavailable.",
        )

    cart = get_or_create_cart(db, current_user.id)
    existing_item = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == product.id)
        .first()
    )

    next_quantity = (existing_item.quantity + payload.quantity) if existing_item else payload.quantity
    if next_quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot add {payload.quantity} more. Only {product.stock} unit(s) of {product.name} available in stock.",
        )

    if existing_item:
        existing_item.quantity = next_quantity
        existing_item.product_name = product.name
        existing_item.unit_price = product.price
        existing_item.image = product.image
        existing_item.unit = product.unit
    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                product_id=product.id,
                product_name=product.name,
                unit_price=product.price,
                image=product.image,
                unit=product.unit,
                quantity=payload.quantity,
            )
        )

    db.commit()
    db.refresh(cart)
    return {
        "success": True,
        "message": f"{product.name} added to cart.",
        "cart": sync_and_format_cart(db, cart, current_user.id),
    }


@router.patch("/items/{product_id}")
def update_cart_item_quantity(
    product_id: int,
    payload: UpdateCartQuantityRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1. Use remove to delete an item.",
        )

    cart = get_or_create_cart(db, current_user.id)
    item = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Product not found in your cart.")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product or not product.is_available:
        raise HTTPException(status_code=400, detail="This product is no longer available.")

    if product.stock <= 0:
        raise HTTPException(
            status_code=400, detail=f"{product.name} is currently out of stock."
        )

    if payload.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {product.stock} unit(s) of {product.name} available in stock.",
        )

    item.quantity = payload.quantity
    item.unit_price = product.price
    item.product_name = product.name
    item.image = product.image
    item.unit = product.unit

    db.commit()
    db.refresh(cart)
    return {
        "success": True,
        "message": "Cart quantity updated.",
        "cart": sync_and_format_cart(db, cart, current_user.id),
    }


@router.delete("/items/{product_id}")
def remove_cart_item(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user.id)
    deleted = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        .delete(synchronize_session=False)
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found in your cart.")

    db.commit()
    db.refresh(cart)
    return {
        "success": True,
        "message": "Product removed from cart.",
        "cart": sync_and_format_cart(db, cart, current_user.id),
    }


@router.delete("")
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user.id)
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete(synchronize_session=False)
    cart.applied_coupon_id = None
    cart.applied_coupon_code = None
    db.commit()
    db.refresh(cart)
    return {
        "success": True,
        "message": "Cart cleared.",
        "cart": sync_and_format_cart(db, cart, current_user.id),
    }


@router.get("/coupons")
def get_available_coupons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    coupons = (
        db.query(Coupon)
        .filter(Coupon.is_active.is_(True), Coupon.expires_at > now)
        .order_by(Coupon.min_order_amount.asc())
        .all()
    )
    return {
        "success": True,
        "coupons": [
            {
                "code": c.code,
                "description": c.description,
                "discountType": c.discount_type,
                "discountValue": c.discount_value,
                "minOrderAmount": c.min_order_amount,
                "maxDiscountAmount": c.max_discount_amount,
                "expiresAt": c.expires_at.isoformat() if c.expires_at else None,
            }
            for c in coupons
        ],
    }


@router.post("/apply-coupon")
def apply_coupon(
    payload: ApplyCouponRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    code = payload.code.strip().upper()
    if not code:
        raise HTTPException(status_code=400, detail="Please enter a coupon code.")

    cart = get_or_create_cart(db, current_user.id)
    if not cart.items:
        raise HTTPException(
            status_code=400, detail="Add items to your cart before applying a coupon."
        )

    if cart.applied_coupon_code:
        if cart.applied_coupon_code == code:
            raise HTTPException(
                status_code=400,
                detail=f"Coupon {code} is already applied to your cart.",
            )
        raise HTTPException(
            status_code=400,
            detail=f"Coupon {cart.applied_coupon_code} is already applied. Remove it before applying another coupon.",
        )

    synced_before = sync_and_format_cart(db, cart, current_user.id)
    coupon = db.query(Coupon).filter(Coupon.code == code).first()
    valid, reason, _discount = validate_and_compute_coupon(
        db, coupon, synced_before["pricing"]["subtotal"], current_user.id
    )
    if not valid or not coupon:
        raise HTTPException(status_code=400, detail=reason or "Invalid coupon code.")

    cart.applied_coupon_id = coupon.id
    cart.applied_coupon_code = coupon.code
    db.commit()
    db.refresh(cart)

    formatted = sync_and_format_cart(db, cart, current_user.id)
    return {
        "success": True,
        "message": f"Coupon {coupon.code} applied! You saved ₹{formatted['pricing']['discount']:.2f}.",
        "cart": formatted,
    }


@router.delete("/remove-coupon")
def remove_coupon(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user.id)
    cart.applied_coupon_id = None
    cart.applied_coupon_code = None
    db.commit()
    db.refresh(cart)
    return {
        "success": True,
        "message": "Coupon removed.",
        "cart": sync_and_format_cart(db, cart, current_user.id),
    }
