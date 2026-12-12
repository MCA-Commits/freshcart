from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import Cart, Coupon, CouponUsage, Product


def round_currency(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def calculate_delivery_charge(subtotal: float) -> float:
    safe_subtotal = round_currency(subtotal)
    if safe_subtotal <= 0:
        return 0.0
    settings = get_settings()
    if safe_subtotal >= settings.free_delivery_threshold:
        return 0.0
    return round_currency(settings.standard_delivery_charge)


def validate_and_compute_coupon(
    db: Session,
    coupon: Optional[Coupon],
    subtotal: float,
    user_id: int,
) -> Tuple[bool, Optional[str], float]:
    if not coupon:
        return False, "Coupon code not found.", 0.0

    if not coupon.is_active:
        return False, "This coupon is no longer active.", 0.0

    if ensure_utc(coupon.expires_at) <= datetime.now(timezone.utc):
        return False, "This coupon has expired.", 0.0

    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return False, "This coupon has reached its maximum usage limit.", 0.0

    usage = (
        db.query(CouponUsage)
        .filter(CouponUsage.coupon_id == coupon.id, CouponUsage.user_id == user_id)
        .first()
    )
    if usage and usage.usage_count >= (coupon.per_user_limit or 1):
        return False, "You have already redeemed this coupon.", 0.0

    min_order = round_currency(coupon.min_order_amount or 0.0)
    if round_currency(subtotal) < min_order:
        return (
            False,
            f"Minimum order subtotal of ${min_order:.2f} is required to apply {coupon.code}.",
            0.0,
        )

    if coupon.discount_type == "percentage":
        raw_discount = (subtotal * float(coupon.discount_value)) / 100.0
    elif coupon.discount_type == "flat":
        raw_discount = float(coupon.discount_value)
    else:
        return False, "Unsupported coupon discount type.", 0.0

    if coupon.max_discount_amount is not None:
        raw_discount = min(raw_discount, float(coupon.max_discount_amount))

    discount_amount = round_currency(max(0.0, min(raw_discount, subtotal)))
    return True, None, discount_amount


def get_or_create_cart(db: Session, user_id: int) -> Cart:
    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def sync_and_format_cart(db: Session, cart: Cart, user_id: int) -> dict:
    settings = get_settings()
    items = list(cart.items or [])
    product_ids = [item.product_id for item in items]

    live_products = (
        db.query(Product).filter(Product.id.in_(product_ids)).all() if product_ids else []
    )
    product_map = {p.id: p for p in live_products}

    subtotal = 0.0
    item_count = 0
    has_stock_issues = False
    dirty = False
    formatted_items = []

    for item in items:
        live = product_map.get(item.product_id)
        current_price = round_currency(live.price if live else item.unit_price)
        current_name = live.name if live else item.product_name
        current_image = live.image if live else item.image
        current_unit = live.unit if live else item.unit
        available_stock = live.stock if live else 0
        is_available = bool(live and live.is_available and live.stock > 0)

        if live and (
            item.unit_price != current_price
            or item.product_name != current_name
            or item.image != current_image
            or item.unit != current_unit
        ):
            item.unit_price = current_price
            item.product_name = current_name
            item.image = current_image
            item.unit = current_unit
            dirty = True

        stock_issue = None
        if not live or not live.is_available:
            stock_issue = "This product is currently unavailable."
            has_stock_issues = True
        elif live.stock <= 0:
            stock_issue = "This product is out of stock."
            has_stock_issues = True
        elif item.quantity > live.stock:
            stock_issue = f"Only {live.stock} unit(s) available in stock."
            has_stock_issues = True

        line_total = round_currency(current_price * item.quantity)
        subtotal = round_currency(subtotal + line_total)
        item_count += item.quantity

        formatted_items.append(
            {
                "productId": item.product_id,
                "name": current_name,
                "productName": current_name,
                "price": current_price,
                "image": current_image,
                "unit": current_unit,
                "quantity": item.quantity,
                "lineTotal": line_total,
                "availableStock": available_stock,
                "isAvailable": is_available,
                "stockIssue": stock_issue,
            }
        )

    applied_coupon_info = None
    discount = 0.0
    coupon_notice = None

    if cart.applied_coupon_code:
        if not formatted_items:
            cart.applied_coupon_id = None
            cart.applied_coupon_code = None
            dirty = True
        else:
            coupon = (
                db.query(Coupon)
                .filter(Coupon.code == cart.applied_coupon_code.upper())
                .first()
            )
            valid, reason, discount_amount = validate_and_compute_coupon(
                db, coupon, subtotal, user_id
            )
            if valid and coupon:
                discount = discount_amount
                applied_coupon_info = {
                    "code": coupon.code,
                    "description": coupon.description,
                    "discountType": coupon.discount_type,
                    "discountValue": coupon.discount_value,
                    "minOrderAmount": coupon.min_order_amount,
                }
            else:
                coupon_notice = (
                    f"Coupon {cart.applied_coupon_code} was removed: {reason}"
                )
                cart.applied_coupon_id = None
                cart.applied_coupon_code = None
                dirty = True

    if dirty:
        db.commit()
        db.refresh(cart)

    delivery_charge = calculate_delivery_charge(subtotal)
    total = round_currency(max(0.0, subtotal + delivery_charge - discount))

    return {
        "id": cart.id,
        "items": formatted_items,
        "itemCount": item_count,
        "appliedCoupon": applied_coupon_info,
        "couponNotice": coupon_notice,
        "hasStockIssues": has_stock_issues,
        "pricing": {
            "subtotal": subtotal,
            "deliveryCharge": delivery_charge,
            "discount": discount,
            "total": total,
            "freeDeliveryThreshold": settings.free_delivery_threshold,
        },
    }
