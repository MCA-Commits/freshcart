from typing import Optional

from fastapi import APIRouter, Depends, Header, Response, status
from fastapi.responses import JSONResponse
from pymongo.database import Database

from ..auth import get_current_user
from ..database import get_db
from ..schemas import PlaceOrderRequest
from ..services.order_service import (
    CheckoutError,
    create_order_from_checkout,
    format_address,
)
from ..services.pricing_service import get_or_create_cart, sync_and_format_cart

router = APIRouter(prefix="/api/checkout", tags=["Checkout"])


@router.get("/summary")
def get_checkout_summary(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    user_id = current_user["_id"]
    cart = get_or_create_cart(db, user_id)
    addresses = db.addresses.find({"userId": user_id}).sort([
        ("isDefault", -1),
        ("updatedAt", -1),
    ])
    return {
        "success": True,
        "cart": sync_and_format_cart(db, cart, user_id),
        "addresses": [format_address(address) for address in addresses],
    }


@router.post("/place-order")
def place_order(
    payload: PlaceOrderRequest,
    response: Response,
    idempotency_key_header: Optional[str] = Header(
        default=None, alias="Idempotency-Key"
    ),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    effective_key = idempotency_key_header or payload.idempotencyKey
    try:
        order, is_duplicate = create_order_from_checkout(
            db=db,
            user_id=current_user["_id"],
            address_id=payload.addressId,
            payment_method=payload.paymentMethod,
            upi_id=payload.upiId,
            idempotency_key=effective_key,
        )
        response.status_code = (
            status.HTTP_200_OK if is_duplicate else status.HTTP_201_CREATED
        )
        return {
            "success": True,
            "duplicate": is_duplicate,
            "message": (
                "Order already placed for this checkout request."
                if is_duplicate
                else "Order placed successfully!"
            ),
            "order": order,
        }
    except CheckoutError as exc:
        body = {"success": False, "message": exc.message}
        if exc.details:
            body["details"] = exc.details
        return JSONResponse(status_code=exc.status_code, content=body)
