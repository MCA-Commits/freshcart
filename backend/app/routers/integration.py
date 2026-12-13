import re
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError
from pymongo.database import Database

from ..auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from ..database import get_db
from ..schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/api", tags=["Authentication and catalogue"])


def _public_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user.get("role", "customer"),
    }


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Database = Depends(get_db)):
    email = payload.email.strip().lower()
    name = payload.name.strip()
    if not name or not email:
        raise HTTPException(
            status_code=400, detail="Name, email, and password are required."
        )

    user = {
        "name": name,
        "email": email,
        "password_hash": hash_password(payload.password),
        "role": "customer",
        "createdAt": datetime.now(timezone.utc),
    }
    try:
        user["_id"] = db.users.insert_one(user).inserted_id
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email is already registered.")

    return {
        "success": True,
        "token": create_access_token(user["_id"]),
        "user": _public_user(user),
    }


@router.post("/auth/login")
def login(payload: LoginRequest, db: Database = Depends(get_db)):
    user = db.users.find_one({"email": payload.email.strip().lower()})
    stored_hash = (user or {}).get("password_hash") or (user or {}).get("passwordHash") or ""
    if not user or not verify_password(payload.password, stored_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return {
        "success": True,
        "token": create_access_token(user["_id"]),
        "user": _public_user(user),
    }


@router.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": _public_user(current_user)}


@router.get("/users/me")
def get_user_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": _public_user(current_user)}


@router.get("/products")
def list_products(
    q: str = Query(default=""),
    category: str = Query(default=""),
    sort: str = Query(default=""),
    db: Database = Depends(get_db),
):
    filters: dict = {}
    if category and category.lower() != "all":
        filters["category"] = {"$regex": f"^{re.escape(category)}$", "$options": "i"}
    if q.strip():
        term = re.escape(q.strip())
        filters["$or"] = [
            {"name": {"$regex": term, "$options": "i"}},
            {"productName": {"$regex": term, "$options": "i"}},
            {"description": {"$regex": term, "$options": "i"}},
            {"category": {"$regex": term, "$options": "i"}},
        ]
    sort_field = {"price-asc": "price", "price-desc": "price"}.get(sort, "category")
    direction = -1 if sort == "price-desc" else 1
    products = db.products.find(filters).sort(sort_field, direction)
    return {
        "success": True,
        "products": [
            {
                "id": str(product["_id"]),
                "name": product.get("name", product.get("productName", "Product")),
                "productName": product.get("name", product.get("productName", "Product")),
                "description": product.get("description", ""),
                "price": float(product.get("price", 0)),
                "image": product.get("image", ""),
                "category": product.get("category", "General"),
                "unit": product.get("unit", "1 unit"),
                "stock": int(product.get("stock", 0)),
                "isAvailable": bool(
                    product.get("isAvailable", product.get("available", True))
                ),
            }
            for product in products
        ],
    }
