import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from ..database import parse_object_id
from .pricing_service import (
    calculate_delivery_charge,
    round_currency,
    validate_and_compute_coupon,
)

UPI_REGEX = re.compile(r"^[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,}$")
ORDER_STATUSES = (
    "Pending",
    "Confirmed",
    "Packed",
    "Out for Delivery",
    "Delivered",
    "Cancelled",
)
STATUS_TRANSITIONS = {
    "Pending": ("Confirmed", "Cancelled"),
    "Confirmed": ("Packed", "Cancelled"),
    "Packed": ("Out for Delivery",),
    "Out for Delivery": ("Delivered",),
    "Delivered": (),
    "Cancelled": (),
}


class CheckoutError(Exception):
    def __init__(
        self, message: str, status_code: int = 400, details: Optional[dict] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


def generate_order_number() -> str:
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"FC-{date_part}-{secrets.token_hex(3).upper()}"


def validate_mandatory_address_fields(data: dict) -> list[str]:
    required = ["fullName", "phone", "street", "city", "state", "postalCode"]
    return [field for field in required if not str(data.get(field) or "").strip()]


def validate_payment_selection(payment_method: str, upi_id: Optional[str]) -> None:
    if payment_method not in ("COD", "UPI"):
        raise CheckoutError("Invalid payment method. Choose COD or UPI.", 400)
    if payment_method == "UPI" and not UPI_REGEX.match(str(upi_id or "").strip()):
        raise CheckoutError("Please enter a valid demo UPI ID (e.g., name@upi).", 400)


def format_address(address: dict) -> dict:
    return {
        "id": str(address["_id"]),
        "label": address.get("label", "Home"),
        "fullName": address.get("fullName", ""),
        "phone": address.get("phone", ""),
        "street": address.get("street", ""),
        "landmark": address.get("landmark", ""),
        "city": address.get("city", ""),
        "state": address.get("state", ""),
        "postalCode": address.get("postalCode", ""),
        "isDefault": bool(address.get("isDefault", False)),
    }


def _order_products(order: dict) -> list[dict]:
    return [
        {
            "productId": str(item["productId"]),
            "productName": item["productName"],
            "productImage": item.get("productImage", ""),
            "quantity": item["quantity"],
            "price": item["price"],
            "subtotal": item["subtotal"],
        }
        for item in order.get("products", [])
    ]


def format_order(order: dict) -> dict:
    address = order["deliveryAddress"]
    order_id = str(order["_id"])
    products = _order_products(order)
    created_at = order.get("createdAt")
    status = order.get("orderStatus", "Pending")
    history = [
        {
            **entry,
            "updatedBy": str(entry["updatedBy"]) if entry.get("updatedBy") else None,
        }
        for entry in order.get("statusHistory", [])
    ]
    return {
        "_id": order_id,
        "id": order_id,
        "orderId": order["orderId"],
        "orderNumber": order["orderId"],
        "userId": str(order["userId"]),
        "status": status,
        "orderStatus": status,
        "paymentMethod": order["paymentMethod"],
        "paymentStatus": order.get("paymentStatus", "Pending"),
        "paymentDetails": {
            "upiId": order.get("upiId"),
            "paymentStatus": order.get("paymentStatus", "Pending"),
        },
        "deliveryAddress": {
            "addressId": str(order.get("addressId", "")),
            "label": address.get("label", "Home"),
            "fullName": address.get("fullName", address.get("name", "")),
            "name": address.get("name", address.get("fullName", "")),
            "phone": address.get("phone", ""),
            "street": address.get("street", address.get("line1", "")),
            "line1": address.get("line1", address.get("street", "")),
            "landmark": address.get("landmark", address.get("line2", "")),
            "line2": address.get("line2", address.get("landmark", "")),
            "city": address.get("city", ""),
            "state": address.get("state", ""),
            "postalCode": address.get("postalCode", ""),
        },
        "pricing": {
            "subtotal": order["subtotal"],
            "deliveryCharge": order["deliveryCharge"],
            "discount": order["discount"],
            "total": order["totalAmount"],
            "couponCode": order.get("couponCode"),
        },
        "items": [
            {
                "productId": product["productId"],
                "name": product["productName"],
                "price": product["price"],
                "image": product["productImage"],
                "quantity": product["quantity"],
                "lineTotal": product["subtotal"],
            }
            for product in products
        ],
        "products": products,
        "subtotal": order["subtotal"],
        "deliveryCharge": order["deliveryCharge"],
        "discount": order["discount"],
        "totalAmount": order["totalAmount"],
        "estimatedDeliveryDate": order.get("estimatedDeliveryDate"),
        "statusHistory": history,
        "cancellationReason": order.get("cancellationReason"),
        "createdAt": created_at,
    }


def create_order_from_checkout(
    db: Database,
    user_id: ObjectId,
    address_id: Optional[str],
    payment_method: str,
    upi_id: Optional[str],
    idempotency_key: Optional[str],
) -> Tuple[dict, bool]:
    normalized_key = str(idempotency_key).strip() if idempotency_key else None
    if normalized_key:
        existing = db.orders.find_one(
            {"userId": user_id, "idempotencyKey": normalized_key}
        )
        if existing:
            return format_order(existing), True

    if not address_id:
        raise CheckoutError("Please select a delivery address.", 400)
    validate_payment_selection(payment_method, upi_id)

    cart = db.carts.find_one({"userId": user_id})
    if not cart or not cart.get("items"):
        raise CheckoutError(
            "Your shopping cart is empty. Add items before checking out.", 400
        )

    address = db.addresses.find_one(
        {"_id": parse_object_id(address_id, "address ID"), "userId": user_id}
    )
    if not address:
        raise CheckoutError(
            "Selected delivery address was not found for your account.", 404
        )
    address_data = format_address(address)
    missing_fields = validate_mandatory_address_fields(address_data)
    if missing_fields:
        raise CheckoutError(
            f"Selected delivery address is missing required fields: {', '.join(missing_fields)}",
            400,
        )

    order_products = []
    unavailable_items = []
    subtotal = 0.0
    for cart_item in cart["items"]:
        product = db.products.find_one({"_id": cart_item["productId"]})
        available = bool(
            product
            and product.get("isAvailable", product.get("available", True))
        )
        if not available:
            unavailable_items.append({
                "productId": str(cart_item["productId"]),
                "name": cart_item.get("name", "Product"),
                "reason": "Product is no longer available.",
            })
            continue
        if product.get("stock", 0) < cart_item["quantity"]:
            stock = product.get("stock", 0)
            unavailable_items.append({
                "productId": str(cart_item["productId"]),
                "name": product.get("name", "Product"),
                "reason": "Product is out of stock." if stock == 0 else f"Only {stock} unit(s) available.",
            })
            continue

        price = round_currency(float(product["price"]))
        line_total = round_currency(price * cart_item["quantity"])
        subtotal = round_currency(subtotal + line_total)
        order_products.append({
            "productId": product["_id"],
            "productName": product["name"],
            "productImage": product.get("image", ""),
            "quantity": cart_item["quantity"],
            "price": price,
            "subtotal": line_total,
        })

    if unavailable_items:
        raise CheckoutError(
            "Some items in your cart are unavailable or exceed current stock.",
            409,
            details={"unavailableItems": unavailable_items},
        )

    coupon = None
    discount = 0.0
    if cart.get("appliedCouponCode"):
        coupon = db.coupons.find_one({"code": cart["appliedCouponCode"].upper()})
        valid, reason, discount = validate_and_compute_coupon(
            db, coupon, subtotal, user_id
        )
        if not valid:
            raise CheckoutError(
                f"Applied coupon {cart['appliedCouponCode']} is invalid: {reason}", 400
            )

    delivery_charge = calculate_delivery_charge(subtotal)
    total = round_currency(max(0.0, subtotal + delivery_charge - discount))
    now = datetime.now(timezone.utc)
    reserved_ids: list[tuple[ObjectId, int]] = []
    order_document = None
    coupon_usage_updated = False

    try:
        for product in order_products:
            available_filter = {
                "$or": [
                    {"isAvailable": True},
                    {"isAvailable": {"$exists": False}, "available": True},
                    {"isAvailable": {"$exists": False}, "available": {"$exists": False}},
                ]
            }
            updated = db.products.find_one_and_update(
                {
                    "_id": product["productId"],
                    "stock": {"$gte": product["quantity"]},
                    **available_filter,
                },
                {"$inc": {"stock": -product["quantity"]}},
                return_document=ReturnDocument.AFTER,
            )
            if not updated:
                raise CheckoutError(
                    f"{product['productName']} does not have enough stock to complete checkout.",
                    409,
                )
            reserved_ids.append((product["productId"], product["quantity"]))

        order_document = {
            "orderId": generate_order_number(),
            "idempotencyKey": normalized_key,
            "userId": user_id,
            "addressId": address["_id"],
            "products": order_products,
            "deliveryAddress": {
                "label": address_data["label"],
                "name": address_data["fullName"],
                "fullName": address_data["fullName"],
                "phone": address_data["phone"],
                "line1": address_data["street"],
                "street": address_data["street"],
                "line2": address_data["landmark"],
                "landmark": address_data["landmark"],
                "city": address_data["city"],
                "state": address_data["state"],
                "postalCode": address_data["postalCode"],
            },
            "subtotal": subtotal,
            "deliveryCharge": delivery_charge,
            "discount": discount,
            "totalAmount": total,
            "couponCode": coupon["code"] if coupon else None,
            "paymentMethod": payment_method,
            "upiId": str(upi_id).strip() if payment_method == "UPI" else None,
            "paymentStatus": "Demo Paid" if payment_method == "UPI" else "Pending",
            "orderStatus": "Pending",
            "estimatedDeliveryDate": now + timedelta(days=3),
            "statusHistory": [{
                "status": "Pending",
                "updatedAt": now,
                "description": "Order placed",
                "updatedBy": user_id,
            }],
            "createdAt": now,
            "updatedAt": now,
        }
        db.orders.insert_one(order_document)

        if coupon:
            db.coupons.update_one({"_id": coupon["_id"]}, {"$inc": {"usedCount": 1}})
            db.coupon_usages.update_one(
                {"couponId": coupon["_id"], "userId": user_id},
                {
                    "$inc": {"usageCount": 1},
                    "$setOnInsert": {"couponId": coupon["_id"], "userId": user_id},
                },
                upsert=True,
            )
            coupon_usage_updated = True

        db.carts.update_one(
            {"_id": cart["_id"]},
            {"$set": {"items": [], "appliedCouponCode": None, "updatedAt": now}},
        )
        return format_order(order_document), False
    except DuplicateKeyError:
        if order_document and order_document.get("_id"):
            db.orders.delete_one({"_id": order_document["_id"]})
        for product_id, quantity in reversed(reserved_ids):
            db.products.update_one({"_id": product_id}, {"$inc": {"stock": quantity}})
        if normalized_key:
            duplicate = db.orders.find_one(
                {"userId": user_id, "idempotencyKey": normalized_key}
            )
            if duplicate:
                return format_order(duplicate), True
        raise
    except Exception:
        if order_document and order_document.get("_id"):
            db.orders.delete_one({"_id": order_document["_id"]})
        for product_id, quantity in reversed(reserved_ids):
            db.products.update_one({"_id": product_id}, {"$inc": {"stock": quantity}})
        if coupon_usage_updated and coupon:
            db.coupons.update_one(
                {"_id": coupon["_id"]}, {"$inc": {"usedCount": -1}}
            )
            db.coupon_usages.update_one(
                {"couponId": coupon["_id"], "userId": user_id},
                {"$inc": {"usageCount": -1}},
            )
        raise
