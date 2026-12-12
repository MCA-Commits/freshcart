from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..auth import (
    EMAIL_RE,
    PHONE_RE,
    check_password_strength,
    create_access_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)
from ..database import get_db
from ..models import Order, Product, TokenBlacklist, User
from ..schemas import LoginRequest, RegisterRequest
from ..services.order_service import format_order

router = APIRouter(prefix="/api", tags=["Integration Compatibility"])
_logout_bearer = HTTPBearer(auto_error=False)


def _format_user(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
    }


def _format_product(p: Product) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "productName": p.name,
        "description": p.description,
        "price": p.price,
        "image": p.image,
        "category": p.category,
        "unit": p.unit,
        "stock": p.stock,
        "isAvailable": p.is_available,
    }


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    name = payload.name.strip()
    email = payload.email.strip().lower()
    phone = (payload.phone or "").strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Name must be at least 2 characters.")
    if not email or not EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="Enter a valid email address.")
    if phone and not PHONE_RE.match(phone):
        raise HTTPException(status_code=400, detail="Enter a valid 10-digit mobile number.")

    is_strong, feedback = check_password_strength(payload.password, email, name)
    if not is_strong:
        raise HTTPException(
            status_code=400,
            detail=f"Password is too weak: {'. '.join(feedback)}",
        )

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email is already registered.")

    user = User(
        name=name,
        email=email,
        phone=phone,
        password_hash=hash_password(payload.password),
        role="customer",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    return {"success": True, "token": token, "user": _format_user(user)}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if not email or not EMAIL_RE.match(email) or not payload.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")

    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user.id)
    return {"success": True, "token": token, "user": _format_user(user)}


@router.post("/auth/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(_logout_bearer),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if credentials and credentials.credentials:
        payload = decode_token(credentials.credentials)
        jti = payload.get("jti")
        exp = payload.get("exp")
        if jti and exp:
            exists = db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first()
            if not exists:
                db.add(
                    TokenBlacklist(
                        jti=jti,
                        expires_at=datetime.fromtimestamp(exp, tz=timezone.utc),
                    )
                )
                db.commit()
    return {"success": True, "message": "Logged out successfully."}


@router.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {"success": True, "user": _format_user(current_user)}


@router.get("/users/me")
def get_user_me(current_user: User = Depends(get_current_user)):
    return {"success": True, "user": _format_user(current_user)}


@router.get("/products")
def list_products(
    q: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    minPrice: Optional[float] = Query(default=None),
    maxPrice: Optional[float] = Query(default=None),
    availability: Optional[str] = Query(default=None),
    sort: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    term = (q or search or "").strip()
    if term:
        pattern = f"%{term}%"
        query = query.filter(
            or_(Product.name.ilike(pattern), Product.category.ilike(pattern))
        )

    if category:
        query = query.filter(Product.category.ilike(category.strip()))

    if minPrice is not None:
        query = query.filter(Product.price >= minPrice)
    if maxPrice is not None:
        query = query.filter(Product.price <= maxPrice)

    if availability == "available":
        query = query.filter(Product.stock > 0, Product.is_available.is_(True))
    elif availability == "unavailable":
        query = query.filter(or_(Product.stock == 0, Product.is_available.is_(False)))

    if sort == "price-asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price-desc":
        query = query.order_by(Product.price.desc())
    elif sort == "name-asc":
        query = query.order_by(Product.name.asc())
    elif sort == "name-desc":
        query = query.order_by(Product.name.desc())
    else:
        query = query.order_by(Product.category.asc(), Product.name.asc())

    products = query.all()
    return {"success": True, "products": [_format_product(p) for p in products]}


@router.get("/products/search")
def search_products(
    q: Optional[str] = Query(default=None),
    query_term: Optional[str] = Query(default=None, alias="query"),
    db: Session = Depends(get_db),
):
    term = (q or query_term or "").strip()
    if not term:
        raise HTTPException(status_code=400, detail="Provide a search term in q or query.")
    pattern = f"%{term}%"
    products = (
        db.query(Product)
        .filter(or_(Product.name.ilike(pattern), Product.category.ilike(pattern)))
        .order_by(Product.name.asc())
        .all()
    )
    return {"success": True, "products": [_format_product(p) for p in products]}


@router.get("/products/category/{category}")
def get_products_by_category(category: str, db: Session = Depends(get_db)):
    products = (
        db.query(Product)
        .filter(Product.category.ilike(category.strip()))
        .order_by(Product.name.asc())
        .all()
    )
    return {"success": True, "products": [_format_product(p) for p in products]}


@router.get("/products/{product_id}")
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    return {"success": True, "product": _format_product(product)}


@router.get("/orders")
def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    orders = (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return {"success": True, "orders": [format_order(o) for o in orders]}


@router.get("/orders/{order_id}")
def get_order_by_id(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.user_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return {"success": True, "order": format_order(order)}
