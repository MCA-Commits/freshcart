"""Authentication, user profile & public catalogue routes."""
from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import auth_controller
from ..middleware.auth import bearer_scheme, get_current_user
from ..models.schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    PasswordStrengthRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
)

router = APIRouter(prefix="/api", tags=["Authentication and Profile"])


@router.post("/auth/password-strength")
def check_password_strength(payload: PasswordStrengthRequest):
    return auth_controller.check_password_strength(payload)


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Database = Depends(get_db)):
    return auth_controller.register_customer(payload, db)


@router.post("/auth/login")
def login(payload: LoginRequest, db: Database = Depends(get_db)):
    return auth_controller.login_user(payload, db)


@router.post("/auth/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Database = Depends(get_db),
):
    return auth_controller.logout_user(credentials, db)


@router.post("/auth/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Database = Depends(get_db)):
    return auth_controller.forgot_password(payload, db)


@router.post("/auth/reset-password/{token}")
def reset_password(
    token: str,
    payload: ResetPasswordRequest,
    db: Database = Depends(get_db),
):
    return auth_controller.reset_password(token, payload, db)


@router.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": auth_controller.public_user(current_user)}


@router.get("/users/me")
def get_user_me(current_user: dict = Depends(get_current_user)):
    return {"success": True, "user": auth_controller.public_user(current_user)}


@router.put("/users/me")
def update_user_me(
    payload: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return auth_controller.update_profile(payload, current_user, db)


@router.put("/users/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return auth_controller.change_password(payload, current_user, db)


@router.get("/products")
def list_products(
    q: str = Query(default=""),
    category: str = Query(default=""),
    sort: str = Query(default=""),
    db: Database = Depends(get_db),
):
    return auth_controller.list_legacy_products(q, category, sort, db)
