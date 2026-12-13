import hashlib
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from pymongo.database import Database

from ..auth import (
    bearer_scheme,
    create_access_token,
    decode_token,
    get_current_user,
    hash_password,
    is_valid_email,
    password_strength_details,
    validate_password_strength,
    verify_password,
)
from ..database import get_db, to_float
from ..schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    PasswordStrengthRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
)

router = APIRouter(prefix="/api", tags=["Authentication and catalogue"])
PHONE_REGEX = re.compile(r"^[0-9]{10}$")


def _public_user(user: dict) -> dict:
    created = user.get("createdAt")
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "phone": user.get("phone", ""),
        "role": user.get("role", "customer"),
        "createdAt": created.isoformat() if isinstance(created, datetime) else created,
    }


def _clean_optional_phone(phone: str) -> str:
    cleaned = re.sub(r"\s+", "", phone or "").strip()
    if cleaned and not PHONE_REGEX.fullmatch(cleaned):
        raise HTTPException(
            status_code=400,
            detail="Phone number must be a valid 10-digit mobile number.",
        )
    return cleaned


@router.post("/auth/password-strength")
def check_password_strength(payload: PasswordStrengthRequest):
    details = password_strength_details(payload.password, payload.email, payload.name)
    return {"success": True, **details}


def _create_user_account(payload: RegisterRequest, role: str, db: Database) -> dict:
    email = payload.email.strip().lower()
    name = payload.name.strip()
    phone = _clean_optional_phone(payload.phone)
    if len(name) < 2:
        raise HTTPException(
            status_code=400, detail="Name must be at least 2 characters long."
        )
    if not is_valid_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address (e.g., name@example.com).",
        )
    password_error = validate_password_strength(payload.password, email, name)
    if password_error:
        raise HTTPException(status_code=400, detail=password_error)

    user = {
        "name": name,
        "email": email,
        "phone": phone,
        "password_hash": hash_password(payload.password),
        "role": role,
        "tokenVersion": 0,
        "createdAt": datetime.now(timezone.utc),
    }
    try:
        user["_id"] = db.users.insert_one(user).inserted_id
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email is already registered.")

    return {
        "success": True,
        "token": create_access_token(user["_id"], user["role"], user["tokenVersion"]),
        "user": _public_user(user),
    }


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Database = Depends(get_db)):
    return _create_user_account(payload, "customer", db)


@router.post("/auth/login")
def login(payload: LoginRequest, db: Database = Depends(get_db)):
    email = payload.email.strip().lower()
    if not is_valid_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address (e.g., name@example.com).",
        )
    if not payload.password:
        raise HTTPException(status_code=400, detail="Password is required.")

    user = db.users.find_one({"email": email})
    stored_hash = (user or {}).get("password_hash") or (user or {}).get("passwordHash") or ""
    if not user or not verify_password(payload.password, stored_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return {
        "success": True,
        "token": create_access_token(
            user["_id"], user.get("role", "customer"), user.get("tokenVersion", 0)
        ),
        "user": _public_user(user),
    }


@router.post("/auth/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Database = Depends(get_db),
):
    if credentials and credentials.scheme.lower() == "bearer":
        try:
            payload = decode_token(credentials.credentials)
            jti = payload.get("jti")
            exp = payload.get("exp")
            expires_at = (
                datetime.fromtimestamp(exp, tz=timezone.utc)
                if isinstance(exp, (int, float))
                else datetime.now(timezone.utc) + timedelta(days=7)
            )
            if jti:
                db.token_blacklists.update_one(
                    {"jti": jti},
                    {"$set": {"jti": jti, "expiresAt": expires_at}},
                    upsert=True,
                )
        except Exception:
            pass
    return {"success": True, "message": "Logged out."}


@router.post("/auth/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Database = Depends(get_db)):
    email = payload.email.strip().lower()
    if not is_valid_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address (e.g., name@example.com).",
        )
    user = db.users.find_one({"email": email})
    dev_link = None
    if user:
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        db.users.update_one(
            {"_id": user["_id"]},
            {
                "$set": {
                    "resetTokenHash": token_hash,
                    "resetTokenExpiresAt": datetime.now(timezone.utc) + timedelta(minutes=15),
                }
            },
        )
        if os.getenv("APP_ENV", "development").lower() != "production":
            dev_link = f"/reset-password/{raw_token}"
    response = {
        "success": True,
        "message": "If an account exists for that email, a password reset link has been generated.",
    }
    if dev_link:
        response["devResetLink"] = dev_link
    return response


@router.post("/auth/reset-password/{token}")
def reset_password(
    token: str,
    payload: ResetPasswordRequest,
    db: Database = Depends(get_db),
):
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)
    user = db.users.find_one(
        {"resetTokenHash": token_hash, "resetTokenExpiresAt": {"$gt": now}}
    )
    if not user:
        raise HTTPException(
            status_code=400,
            detail="Reset link is invalid or has expired.",
        )
    password_error = validate_password_strength(
        payload.password, user.get("email", ""), user.get("name", "")
    )
    if password_error:
        raise HTTPException(status_code=400, detail=password_error)

    db.users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {"password_hash": hash_password(payload.password)},
            "$inc": {"tokenVersion": 1},
            "$unset": {"resetTokenHash": "", "resetTokenExpiresAt": ""},
        },
    )
    return {"success": True, "message": "Password has been reset successfully."}


@router.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": _public_user(current_user)}


@router.get("/users/me")
def get_user_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": _public_user(current_user)}


@router.put("/users/me")
def update_user_me(
    payload: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    name = payload.name.strip()
    if len(name) < 2:
        raise HTTPException(
            status_code=400, detail="Name must be at least 2 characters long."
        )
    phone = _clean_optional_phone(payload.phone)
    updated = db.users.find_one_and_update(
        {"_id": current_user["_id"]},
        {"$set": {"name": name, "phone": phone, "updatedAt": datetime.now(timezone.utc)}},
        return_document=ReturnDocument.AFTER,
    )
    return {"success": True, "user": _public_user(updated)}


@router.put("/users/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    stored_hash = current_user.get("password_hash") or current_user.get("passwordHash") or ""
    if not verify_password(payload.currentPassword, stored_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    password_error = validate_password_strength(
        payload.newPassword, current_user.get("email", ""), current_user.get("name", "")
    )
    if password_error:
        raise HTTPException(status_code=400, detail=password_error)
    updated = db.users.find_one_and_update(
        {"_id": current_user["_id"]},
        {
            "$set": {
                "password_hash": hash_password(payload.newPassword),
                "updatedAt": datetime.now(timezone.utc),
            },
            "$inc": {"tokenVersion": 1},
        },
        return_document=ReturnDocument.AFTER,
    )
    new_token = create_access_token(
        updated["_id"], updated.get("role", "customer"), updated.get("tokenVersion", 0)
    )
    return {
        "success": True,
        "token": new_token,
        "user": _public_user(updated),
    }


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
                "price": to_float(product.get("price", 0)),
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
