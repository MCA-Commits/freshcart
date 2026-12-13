import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from ..config.settings import get_settings
from ..config.database import get_db

bearer_scheme = HTTPBearer(auto_error=False)

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
COMMON_PASSWORDS = {
    "password", "password1", "password123", "12345678", "123456789", "1234567890",
    "qwerty123", "qwertyuiop", "iloveyou", "admin123", "welcome1", "welcome123",
    "letmein123", "abc12345", "freshcart", "freshcart123", "grocery123",
}


def is_valid_email(email: str) -> bool:
    cleaned = (email or "").strip()
    if not cleaned or ".." in cleaned or not EMAIL_RE.fullmatch(cleaned):
        return False
    local, domain = cleaned.split("@", 1)
    if local.startswith(".") or local.endswith(".") or domain.startswith(".") or domain.endswith("."):
        return False
    return True


def password_strength_details(password: str, email: str = "", name: str = "") -> dict:
    value = password or ""
    lower_val = value.lower()
    email_local = (email or "").split("@")[0].strip().lower()
    name_parts = [p.strip().lower() for p in re.split(r"\s+", name or "") if len(p.strip()) >= 3]
    contains_personal = bool(
        (email_local and len(email_local) >= 3 and email_local in lower_val)
        or any(part in lower_val for part in name_parts)
    )
    checks = {
        "length": len(value) >= 8,
        "lower": bool(re.search(r"[a-z]", value)),
        "upper": bool(re.search(r"[A-Z]", value)),
        "number": bool(re.search(r"\d", value)),
        "symbol": bool(re.search(r"[\W_]", value)),
        "notCommon": lower_val not in COMMON_PASSWORDS,
        "noPersonal": not contains_personal,
    }
    score = sum([
        1 if checks["length"] else 0,
        1 if checks["lower"] and checks["upper"] else 0,
        1 if checks["number"] or checks["symbol"] else 0,
        1 if len(value) >= 12 and checks["number"] and checks["symbol"] else 0,
    ])
    if not checks["notCommon"]:
        score = 0
    error = validate_password_strength(value, email, name)
    return {
        "score": min(score, 4),
        "checks": checks,
        "valid": error is None,
        "message": error or "Strong password.",
    }


def validate_password_strength(password: str, email: str = "", name: str = "") -> str | None:
    if not password or not password.strip() or len(password) < 8:
        return "Password must be at least 8 characters long."
    if password.lower() in COMMON_PASSWORDS:
        return "Password is too common. Please choose a stronger password."
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_num_or_sym = bool(re.search(r"[\d\W_]", password))
    if not (has_lower and has_upper and has_num_or_sym):
        return "Password must include uppercase, lowercase, and at least one number or symbol."
    return None


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    )
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    if stored_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
        except ValueError:
            return False
    try:
        salt, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    )
    return hmac.compare_digest(digest.hex(), expected_hex)


def create_access_token(
    user_id: ObjectId, role: str = "customer", token_version: int = 0
) -> str:
    payload = {
        "sub": str(user_id),
        "role": role,
        "tokenVersion": token_version,
        "jti": secrets.token_hex(16),
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return jwt.encode(payload, get_settings().jwt_secret, algorithm="HS256")


def decode_token(token: str) -> dict:
    return jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> dict:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token.",
        )

    try:
        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub") or payload.get("id")
        if not user_id or not ObjectId.is_valid(str(user_id)):
            raise ValueError("Invalid user ID")
    except (jwt.PyJWTError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        )

    jti = payload.get("jti")
    if jti and db.token_blacklists.find_one({"jti": jti}):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has been logged out. Please sign in again.",
        )

    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user no longer exists.",
        )
    if payload.get("tokenVersion", 0) != user.get("tokenVersion", 0):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired after password change. Please log in again.",
        )
    return user


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return current_user
