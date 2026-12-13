from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pymongo.database import Database

from ..auth import get_current_user
from ..database import (
    find_product_by_id,
    get_db,
    is_product_sellable,
    parse_object_id,
)
from ..schemas import AddCartItemRequest, ApplyCouponRequest, UpdateCartQuantityRequest
from ..services.pricing_service import (
    get_or_create_cart,
    sync_and_format_cart,
    validate_and_compute_coupon,
)

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def _is_available(product: dict) -> bool:
    return bool(product.get("isAvailable", product.get("available", True)))


@router.get("")
def get_cart(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user["_id"])
    return {
        "success": True,
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }


@router.post("/items")
def add_to_cart(
    payload: AddCartItemRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    product_id = parse_object_id(payload.productId, "product ID")
    product = find_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    prod_name = product.get("name") or product.get("productName") or "Product"
    sellable, reason = is_product_sellable(product)
    if not sellable or product.get("stock", 0) <= 0:
        raise HTTPException(
            status_code=400,
            detail=reason or f"{prod_name} is currently out of stock or unavailable.",
        )

    cart = get_or_create_cart(db, current_user["_id"])
    items = cart.get("items", [])
    existing = next((item for item in items if item["productId"] == product_id), None)
    next_quantity = (existing["quantity"] if existing else 0) + payload.quantity
    if next_quantity > product["stock"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot add {payload.quantity} more. Only {product['stock']} unit(s) of {prod_name} available in stock.",
        )
    if existing:
        existing["quantity"] = next_quantity
    else:
        items.append({
            "productId": product_id,
            "quantity": payload.quantity,
            "name": prod_name,
            "price": float(product.get("price", 0)),
            "image": product.get("image", ""),
            "unit": product.get("unit", "1 unit"),
        })
    db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": items, "updatedAt": datetime.now(timezone.utc)}},
    )
    cart["items"] = items
    return {
        "success": True,
        "message": f"{prod_name} added to cart.",
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }


@router.patch("/items/{product_id}")
def update_cart_item_quantity(
    product_id: str,
    payload: UpdateCartQuantityRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_product_id = parse_object_id(product_id, "product ID")
    cart = get_or_create_cart(db, current_user["_id"])
    item = next(
        (
            item
            for item in cart.get("items", [])
            if item["productId"] == parsed_product_id
        ),
        None,
    )
    if not item:
        raise HTTPException(status_code=404, detail="Product not found in your cart.")
    product = find_product_by_id(db, parsed_product_id)
    sellable, reason = is_product_sellable(product)
    if not sellable:
        raise HTTPException(status_code=400, detail=reason or "This product is no longer available.")
    prod_name = product.get("name") or product.get("productName") or "Product"
    if product.get("stock", 0) <= 0:
        raise HTTPException(
            status_code=400, detail=f"{prod_name} is currently out of stock."
        )
    if payload.quantity > product["stock"]:
        raise HTTPException(
            status_code=400,
            detail=f"Only {product['stock']} unit(s) of {prod_name} available in stock.",
        )

    item["quantity"] = payload.quantity
    db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": cart["items"], "updatedAt": datetime.now(timezone.utc)}},
    )
    return {
        "success": True,
        "message": "Cart quantity updated.",
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }


@router.delete("/items/{product_id}")
def remove_cart_item(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_product_id = parse_object_id(product_id, "product ID")
    cart = get_or_create_cart(db, current_user["_id"])
    items = [
        item for item in cart.get("items", [])
        if item["productId"] != parsed_product_id
    ]
    if len(items) == len(cart.get("items", [])):
        raise HTTPException(status_code=404, detail="Product not found in your cart.")
    db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"items": items, "updatedAt": datetime.now(timezone.utc)}},
    )
    cart["items"] = items
    return {
        "success": True,
        "message": "Product removed from cart.",
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }


@router.delete("")
def clear_cart(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user["_id"])
    db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {
            "items": [],
            "appliedCouponCode": None,
            "updatedAt": datetime.now(timezone.utc),
        }},
    )
    cart.update({"items": [], "appliedCouponCode": None})
    return {
        "success": True,
        "message": "Cart cleared.",
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }


@router.get("/coupons")
def get_available_coupons(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    coupons = db.coupons.find({
        "isActive": True,
        "expiresAt": {"$gt": now},
    }).sort("minOrderAmount", 1)
    return {
        "success": True,
        "coupons": [
            {
                "code": coupon["code"],
                "description": coupon.get("description", ""),
                "discountType": coupon["discountType"],
                "discountValue": coupon["discountValue"],
                "minOrderAmount": coupon.get("minOrderAmount", 0.0),
                "maxDiscountAmount": coupon.get("maxDiscountAmount"),
                "expiresAt": coupon["expiresAt"].isoformat(),
            }
            for coupon in coupons
        ],
    }


@router.post("/apply-coupon")
def apply_coupon(
    payload: ApplyCouponRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    code = payload.code.strip().upper()
    if not code:
        raise HTTPException(status_code=400, detail="Please enter a coupon code.")

    cart = get_or_create_cart(db, current_user["_id"])
    if not cart.get("items"):
        raise HTTPException(
            status_code=400, detail="Add items to your cart before applying a coupon."
        )
    current_code = cart.get("appliedCouponCode")
    if current_code:
        if current_code == code:
            raise HTTPException(
                status_code=400, detail=f"Coupon {code} is already applied to your cart."
            )
        raise HTTPException(
            status_code=400,
            detail=f"Coupon {current_code} is already applied. Remove it before applying another coupon.",
        )

    formatted = sync_and_format_cart(db, cart, current_user["_id"])
    coupon = db.coupons.find_one({"code": code})
    valid, reason, _discount = validate_and_compute_coupon(
        db, coupon, formatted["pricing"]["subtotal"], current_user["_id"]
    )
    if not valid or not coupon:
        raise HTTPException(status_code=400, detail=reason or "Invalid coupon code.")

    db.carts.update_one(
        {"_id": cart["_id"]},
        {"$set": {"appliedCouponCode": coupon["code"]}},
    )
    cart["appliedCouponCode"] = coupon["code"]
    formatted = sync_and_format_cart(db, cart, current_user["_id"])
    return {
        "success": True,
        "message": f"Coupon {coupon['code']} applied! You saved ₹{formatted['pricing']['discount']:.2f}.",
        "cart": formatted,
    }


@router.delete("/remove-coupon")
def remove_coupon(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    cart = get_or_create_cart(db, current_user["_id"])
    db.carts.update_one(
        {"_id": cart["_id"]}, {"$set": {"appliedCouponCode": None}}
    )
    cart["appliedCouponCode"] = None
    return {
        "success": True,
        "message": "Coupon removed.",
        "cart": sync_and_format_cart(db, cart, current_user["_id"]),
    }
