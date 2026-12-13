import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.database import Database

from ..auth import get_current_user
from ..database import get_db, parse_object_id
from ..schemas import CancelOrderRequest, UpdateOrderStatusRequest
from ..services.order_service import (
    ORDER_STATUSES,
    STATUS_TRANSITIONS,
    format_order,
)

router = APIRouter(prefix="/api/orders", tags=["Orders"])


def _can_access(order: dict, current_user: dict) -> bool:
    return (
        current_user.get("role") in ("admin", "delivery")
        or order["userId"] == current_user["_id"]
    )


def _require_access(order: dict, current_user: dict) -> None:
    if not _can_access(order, current_user):
        raise HTTPException(
            status_code=403, detail="You are not allowed to access this order."
        )


@router.get("/my-orders")
def get_my_orders(
    status: str | None = None,
    orderId: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    query: dict = {"userId": current_user["_id"]}
    if status:
        query["orderStatus"] = status
    if orderId:
        query["orderId"] = {"$regex": re.escape(orderId), "$options": "i"}
    total = db.orders.count_documents(query)
    orders = db.orders.find(query).sort("createdAt", -1).skip((page - 1) * limit).limit(limit)
    return {
        "orders": [format_order(order) for order in orders],
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        },
    }


@router.get("/history")
def get_order_history(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    query = {} if current_user.get("role") in ("admin", "delivery") else {
        "userId": current_user["_id"]
    }
    total = db.orders.count_documents(query)
    orders = db.orders.find(query).sort("createdAt", -1).skip((page - 1) * limit).limit(limit)
    return {
        "orders": [format_order(order) for order in orders],
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        },
    }


@router.get("/{order_id}/track")
def track_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    order = db.orders.find_one({"_id": parse_object_id(order_id, "order ID")})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _require_access(order, current_user)
    return {
        "orderId": order["orderId"],
        "currentStatus": order["orderStatus"],
        "estimatedDeliveryDate": order.get("estimatedDeliveryDate"),
        "statusHistory": [
            {
                **entry,
                "updatedBy": str(entry["updatedBy"]) if entry.get("updatedBy") else None,
            }
            for entry in order.get("statusHistory", [])
        ],
    }


@router.get("/{order_id}")
def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    order = db.orders.find_one({"_id": parse_object_id(order_id, "order ID")})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _require_access(order, current_user)
    formatted = format_order(order)
    user = db.users.find_one({"_id": order["userId"]}, {"name": 1, "email": 1})
    formatted["userId"] = {
        "id": str(order["userId"]),
        "name": user.get("name", "Customer") if user else "Customer",
        "email": user.get("email", "") if user else "",
    }
    return formatted


@router.patch("/{order_id}/cancel")
def cancel_order(
    order_id: str,
    payload: CancelOrderRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_id = parse_object_id(order_id, "order ID")
    order = db.orders.find_one({"_id": parsed_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    _require_access(order, current_user)
    if order["orderStatus"] not in ("Pending", "Confirmed"):
        raise HTTPException(status_code=409, detail="This order can no longer be cancelled.")

    now = datetime.now(timezone.utc)
    reason = payload.reason.strip()
    updated = db.orders.find_one_and_update(
        {"_id": parsed_id, "orderStatus": {"$in": ["Pending", "Confirmed"]}},
        {
            "$set": {
                "orderStatus": "Cancelled",
                "cancellationReason": reason,
                "cancellationTime": now,
                "updatedAt": now,
            },
            "$push": {
                "statusHistory": {
                    "status": "Cancelled",
                    "updatedAt": now,
                    "description": f"Cancelled: {reason}",
                    "updatedBy": current_user["_id"],
                }
            },
        },
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        raise HTTPException(status_code=409, detail="This order can no longer be cancelled.")
    for product in updated.get("products", []):
        db.products.update_one(
            {"_id": product["productId"]},
            {"$inc": {"stock": product["quantity"]}},
        )
    return format_order(updated)


@router.patch("/{order_id}/status")
def update_order_status(
    order_id: str,
    payload: UpdateOrderStatusRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    if current_user.get("role") not in ("admin", "delivery"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    if payload.status not in ORDER_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid order status.")
    parsed_id = parse_object_id(order_id, "order ID")
    order = db.orders.find_one({"_id": parsed_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    if payload.status not in STATUS_TRANSITIONS.get(order["orderStatus"], ()):
        raise HTTPException(
            status_code=409,
            detail=f"Cannot change status from {order['orderStatus']} to {payload.status}.",
        )

    now = datetime.now(timezone.utc)
    updated = db.orders.find_one_and_update(
        {"_id": parsed_id, "orderStatus": order["orderStatus"]},
        {
            "$set": {"orderStatus": payload.status, "updatedAt": now},
            "$push": {
                "statusHistory": {
                    "status": payload.status,
                    "updatedAt": now,
                    "description": payload.description or f"Status changed to {payload.status}",
                    "updatedBy": current_user["_id"],
                }
            },
        },
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        raise HTTPException(status_code=409, detail="Order status changed concurrently.")
    return format_order(updated)
