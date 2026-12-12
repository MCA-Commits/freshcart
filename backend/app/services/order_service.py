import re
import secrets
from datetime import datetime, timezone
from typing import Optional, Tuple
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import (
    Address,
    Cart,
    CartItem,
    Coupon,
    CouponUsage,
    Order,
    OrderItem,
    Product,
)
from .pricing_service import (
    calculate_delivery_charge,
    round_currency,
    validate_and_compute_coupon,
)

UPI_REGEX = re.compile(r"^[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,}$")


class CheckoutError(Exception):
    def __init__(self, message: str, status_code: int = 400, details: Optional[dict] = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


def generate_order_number() -> str:
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    rand_part = secrets.token_hex(3).upper()
    return f"FC-{date_part}-{rand_part}"


def validate_mandatory_address_fields(data: dict) -> list[str]:
    required = ["fullName", "phone", "street", "city", "state", "postalCode"]
    return [field for field in required if not str(data.get(field) or "").strip()]


def validate_payment_selection(payment_method: str, upi_id: Optional[str]) -> None:
    if payment_method not in ("COD", "UPI"):
        raise CheckoutError("Invalid payment method. Choose COD or UPI.", 400)
    if payment_method == "UPI":
        clean_upi = str(upi_id or "").strip()
        if not UPI_REGEX.match(clean_upi):
            raise CheckoutError("Please enter a valid demo UPI ID (e.g., name@upi).", 400)


def format_address(addr: Address) -> dict:
    return {
        "id": addr.id,
        "label": addr.label,
        "fullName": addr.full_name,
        "phone": addr.phone,
        "street": addr.street,
        "line1": addr.street,
        "landmark": addr.landmark,
        "line2": addr.landmark,
        "city": addr.city,
        "state": addr.state,
        "postalCode": addr.postal_code,
        "pincode": addr.postal_code,
        "isDefault": addr.is_default,
    }


def format_order(order: Order) -> dict:
    return {
        "id": order.id,
        "orderNumber": order.order_number,
        "status": order.status,
        "paymentMethod": order.payment_method,
        "paymentDetails": {
            "upiId": order.upi_id,
            "paymentStatus": order.payment_status,
        },
        "deliveryAddress": {
            "addressId": order.address_id,
            "label": order.address_label,
            "fullName": order.recipient_name,
            "phone": order.recipient_phone,
            "street": order.street,
            "line1": order.street,
            "landmark": order.landmark,
            "line2": order.landmark,
            "city": order.city,
            "state": order.state,
            "postalCode": order.postal_code,
            "pincode": order.postal_code,
        },
        "pricing": {
            "subtotal": order.subtotal,
            "deliveryCharge": order.delivery_charge,
            "discount": order.discount,
            "total": order.total,
            "couponCode": order.coupon_code,
        },
        "items": [
            {
                "productId": item.product_id,
                "name": item.product_name,
                "productName": item.product_name,
                "price": item.unit_price,
                "image": item.image,
                "unit": item.unit,
                "quantity": item.quantity,
                "lineTotal": item.line_total,
            }
            for item in order.items
        ],
        "createdAt": order.created_at.isoformat() if order.created_at else None,
    }


def create_order_from_checkout(
    db: Session,
    user_id: int,
    address_id: Optional[int],
    payment_method: str,
    upi_id: Optional[str],
    idempotency_key: Optional[str],
) -> Tuple[dict, bool]:
    normalized_key = str(idempotency_key).strip() if idempotency_key else None

    if normalized_key:
        existing_order = (
            db.query(Order)
            .filter(Order.user_id == user_id, Order.idempotency_key == normalized_key)
            .first()
        )
        if existing_order:
            return format_order(existing_order), True

    if not address_id:
        raise CheckoutError("Please select a delivery address.", 400)

    validate_payment_selection(payment_method, upi_id)

    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    if not cart or not cart.items:
        raise CheckoutError(
            "Your shopping cart is empty. Add items before checking out.", 400
        )

    address = (
        db.query(Address)
        .filter(Address.id == address_id, Address.user_id == user_id)
        .first()
    )
    if not address:
        raise CheckoutError(
            "Selected delivery address was not found for your account.", 404
        )

    missing_fields = validate_mandatory_address_fields(
        {
            "fullName": address.full_name,
            "phone": address.phone,
            "street": address.street,
            "city": address.city,
            "state": address.state,
            "postalCode": address.postal_code,
        }
    )
    if missing_fields:
        raise CheckoutError(
            f"Selected delivery address is missing required fields: {', '.join(missing_fields)}",
            400,
        )

    product_ids = [item.product_id for item in cart.items]
    live_products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    product_map = {p.id: p for p in live_products}

    unavailable_items = []
    order_item_specs = []
    subtotal = 0.0

    for cart_item in cart.items:
        live = product_map.get(cart_item.product_id)
        if not live or not live.is_available:
            unavailable_items.append(
                {
                    "productId": cart_item.product_id,
                    "name": cart_item.product_name,
                    "reason": "Product is no longer available.",
                }
            )
            continue

        if live.stock < cart_item.quantity:
            reason = (
                "Product is out of stock."
                if live.stock == 0
                else f"Only {live.stock} unit(s) available."
            )
            unavailable_items.append(
                {
                    "productId": cart_item.product_id,
                    "name": live.name,
                    "reason": reason,
                }
            )
            continue

        unit_price = round_currency(live.price)
        line_total = round_currency(unit_price * cart_item.quantity)
        subtotal = round_currency(subtotal + line_total)
        order_item_specs.append(
            {
                "product_id": live.id,
                "product_name": live.name,
                "unit_price": unit_price,
                "image": live.image,
                "unit": live.unit,
                "quantity": cart_item.quantity,
                "line_total": line_total,
            }
        )

    if unavailable_items:
        raise CheckoutError(
            "Some items in your cart are unavailable or exceed current stock.",
            409,
            details={"unavailableItems": unavailable_items},
        )

    applied_coupon: Optional[Coupon] = None
    discount = 0.0
    if cart.applied_coupon_code:
        applied_coupon = (
            db.query(Coupon)
            .filter(Coupon.code == cart.applied_coupon_code.upper())
            .first()
        )
        valid, reason, discount_amount = validate_and_compute_coupon(
            db, applied_coupon, subtotal, user_id
        )
        if not valid:
            raise CheckoutError(
                f"Applied coupon {cart.applied_coupon_code} is invalid: {reason}", 400
            )
        discount = discount_amount

    delivery_charge = calculate_delivery_charge(subtotal)
    total = round_currency(max(0.0, subtotal + delivery_charge - discount))

    try:
        for spec in order_item_specs:
            updated_rows = (
                db.query(Product)
                .filter(
                    Product.id == spec["product_id"],
                    Product.is_available.is_(True),
                    Product.stock >= spec["quantity"],
                )
                .update({Product.stock: Product.stock - spec["quantity"]}, synchronize_session=False)
            )
            if updated_rows == 0:
                raise CheckoutError(
                    f"{spec['product_name']} does not have enough stock to complete checkout.",
                    409,
                )

        order = Order(
            order_number=generate_order_number(),
            user_id=user_id,
            address_id=address.id,
            address_label=address.label,
            recipient_name=address.full_name,
            recipient_phone=address.phone,
            street=address.street,
            landmark=address.landmark or "",
            city=address.city,
            state=address.state,
            postal_code=address.postal_code,
            payment_method=payment_method,
            upi_id=str(upi_id).strip() if payment_method == "UPI" else None,
            payment_status="Demo Paid" if payment_method == "UPI" else "Pending",
            subtotal=subtotal,
            delivery_charge=delivery_charge,
            discount=discount,
            total=total,
            coupon_code=applied_coupon.code if applied_coupon else None,
            status="Placed",
            idempotency_key=normalized_key,
        )
        db.add(order)
        db.flush()

        for spec in order_item_specs:
            db.add(OrderItem(order_id=order.id, **spec))

        if applied_coupon:
            applied_coupon.used_count += 1
            usage = (
                db.query(CouponUsage)
                .filter(
                    CouponUsage.coupon_id == applied_coupon.id,
                    CouponUsage.user_id == user_id,
                )
                .first()
            )
            if usage:
                usage.usage_count += 1
            else:
                db.add(
                    CouponUsage(
                        coupon_id=applied_coupon.id, user_id=user_id, usage_count=1
                    )
                )

        # Clear cart ONLY after order creation succeeds in the same transaction
        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete(synchronize_session=False)
        cart.applied_coupon_id = None
        cart.applied_coupon_code = None

        db.commit()
        db.refresh(order)
        return format_order(order), False

    except IntegrityError:
        db.rollback()
        if normalized_key:
            duplicate_order = (
                db.query(Order)
                .filter(Order.user_id == user_id, Order.idempotency_key == normalized_key)
                .first()
            )
            if duplicate_order:
                return format_order(duplicate_order), True
        raise
    except Exception:
        db.rollback()
        raise
