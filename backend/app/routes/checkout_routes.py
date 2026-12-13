"""Checkout routes."""
from typing import Optional

from fastapi import APIRouter, Depends, Header, Response
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import checkout_controller
from ..middleware.auth import get_current_user
from ..models.schemas import PlaceOrderRequest

router = APIRouter(prefix="/api/checkout", tags=["Checkout"])


@router.get("/summary")
def get_checkout_summary(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return checkout_controller.get_checkout_summary(current_user, db)


@router.post("/place-order")
def place_order(
    payload: PlaceOrderRequest,
    response: Response,
    idempotency_key_header: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return checkout_controller.place_order(
        payload, response, idempotency_key_header, current_user, db
    )
