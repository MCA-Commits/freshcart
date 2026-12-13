from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple

from bson import ObjectId
from pymongo.database import Database
from pymongo import ReturnDocument

from ..config.settings import get_settings
from ..config.database import find_products_by_ids, is_product_sellable


def round_currency(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def calculate_delivery_charge(subtotal: float) -> float:
    safe_subtotal = round_currency(subtotal)
    if safe_subtotal <= 0:
        return 0.0
    settings = get_settings()
    if safe_subtotal >= settings.free_delivery_threshold:
        return 0.0
    return round_currency(settings.standard_delivery_charge)


def validate_and_compute_coupon(
    db: Database,
    coupon: Optional[dict],
    subtotal: float,
    user_id: ObjectId,
) -> Tuple[bool, Optional[str], float]:
    if not coupon:
        return False, "Coupon code not found.", 0.0
    if not coupon.get("isActive", True):
        return False, "This coupon is no longer active.", 0.0

    expiry = coupon.get("expiresAt")
    if expiry and ensure_utc(expiry) <= datetime.now(timezone.utc):
        return False, "This coupon has expired.", 0.0

    usage_limit = coupon.get("usageLimit")
    if usage_limit is not None and coupon.get("usedCount", 0) >= usage_limit:
        return False, "This coupon has reached its maximum usage limit.", 0.0

    usage = db.coupon_usages.find_one(
        {"couponId": coupon["_id"], "userId": user_id}
    )
    if usage and usage.get("usageCount", 0) >= coupon.get("perUserLimit", 1):
        return False, "You have already redeemed this coupon.", 0.0

    min_order = round_currency(coupon.get("minOrderAmount", 0.0))
    if round_currency(subtotal) < min_order:
        return (
            False,
            f"Minimum order subtotal of ₹{min_order:.2f} is required to apply {coupon['code']}.",
            0.0,
        )

    discount_type = coupon.get("discountType")
    discount_value = float(coupon.get("discountValue", 0.0))
    if discount_type == "percentage":
        raw_discount = subtotal * discount_value / 100.0
    elif discount_type == "flat":
        raw_discount = discount_value
    else:
        return False, "Unsupported coupon discount type.", 0.0

    max_discount = coupon.get("maxDiscountAmount")
    if max_discount is not None:
        raw_discount = min(raw_discount, float(max_discount))
    return True, None, round_currency(max(0.0, min(raw_discount, subtotal)))


def get_or_create_cart(db: Database, user_id: ObjectId) -> dict:
    return db.carts.find_one_and_update(
        {"userId": user_id},
        {"$setOnInsert": {
            "userId": user_id,
            "items": [],
            "appliedCouponCode": None,
            "createdAt": datetime.now(timezone.utc),
        }},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )


def sync_and_format_cart(db: Database, cart: dict, user_id: ObjectId) -> dict:
    settings = get_settings()
    items = cart.get("items", [])
    product_ids = [item["productId"] for item in items]
    live_products = find_products_by_ids(db, product_ids)

    subtotal = 0.0
    item_count = 0
    has_stock_issues = False
    formatted_items = []

    for item in items:
        live = live_products.get(item["productId"])
        current_price = round_currency(
            live.get("price", item.get("price", 0.0)) if live else item.get("price", 0.0)
        )
        current_name = (
            (live.get("name") or live.get("productName") or item.get("name", "Unavailable product"))
            if live
            else item.get("name", "Unavailable product")
        )
        current_image = live.get("image", item.get("image", "")) if live else item.get("image", "")
        current_unit = live.get("unit", item.get("unit", "1 unit")) if live else item.get("unit", "1 unit")
        available_stock = live.get("stock", 0) if live else 0
        sellable, sellable_reason = is_product_sellable(live)
        is_available = bool(sellable and available_stock > 0)
        stock_issue = None

        if not sellable:
            stock_issue = sellable_reason or "This product is currently unavailable."
        elif available_stock <= 0:
            stock_issue = "This product is out of stock."
        elif item["quantity"] > available_stock:
            stock_issue = f"Only {available_stock} unit(s) available in stock."

        if stock_issue:
            has_stock_issues = True
        line_total = round_currency(current_price * item["quantity"])
        subtotal = round_currency(subtotal + line_total)
        item_count += item["quantity"]
        formatted_items.append({
            "productId": str(item["productId"]),
            "name": current_name,
            "price": current_price,
            "image": current_image,
            "unit": current_unit,
            "quantity": item["quantity"],
            "lineTotal": line_total,
            "availableStock": available_stock,
            "isAvailable": is_available,
            "stockIssue": stock_issue,
        })

    applied_coupon_info = None
    coupon_notice = None
    discount = 0.0
    code = cart.get("appliedCouponCode")
    if code:
        coupon = db.coupons.find_one({"code": code.upper()})
        valid, reason, discount = validate_and_compute_coupon(
            db, coupon, subtotal, user_id
        )
        if valid and coupon:
            applied_coupon_info = {
                "code": coupon["code"],
                "description": coupon.get("description", ""),
                "discountType": coupon["discountType"],
                "discountValue": coupon["discountValue"],
                "minOrderAmount": coupon.get("minOrderAmount", 0.0),
            }
        else:
            coupon_notice = f"Coupon {code} was removed: {reason}"
            db.carts.update_one(
                {"_id": cart["_id"]},
                {"$set": {"appliedCouponCode": None}},
            )

    delivery_charge = calculate_delivery_charge(subtotal)
    total = round_currency(max(0.0, subtotal + delivery_charge - discount))
    return {
        "id": str(cart["_id"]),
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
