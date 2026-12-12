import hashlib
import hmac
import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import TokenBlacklist, User

bearer_scheme = HTTPBearer(auto_error=False)

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")
COMMON_PASSWORDS = {
    "password", "password1", "password123", "12345678", "123456789", "1234567890",
    "qwerty123", "qwertyuiop", "iloveyou", "admin123", "welcome1", "welcome123",
    "letmein123", "abc12345", "freshcart", "freshcart123", "grocery123",
}


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return hmac.compare_digest(digest.hex(), expected_hex)


def check_password_strength(password: str, email: str = "", name: str = "") -> tuple[bool, list[str]]:
    feedback = []
    classes = sum(
        bool(re.search(p, password)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^A-Za-z0-9]")
    )
    if len(password) < 8:
        feedback.append("Use at least 8 characters")
    if classes < 3 and len(password) >= 8:
        feedback.append("Mix at least three of: lower-case, upper-case, numbers, symbols")
    lowered = password.lower()
    if lowered in COMMON_PASSWORDS:
        feedback.append("This password is too common")
    email_local = email.lower().split("@")[0]
    personal = [p for p in re.split(r"[\s._\-+]+", name.lower()) + [email_local] if len(p) >= 3]
    if any(p in lowered for p in personal):
        feedback.append("Do not include your name or email in the password")
    return len(password) >= 8 and classes >= 3 and not feedback, feedback


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user_id),
        "id": user_id,
        "jti": str(uuid.uuid4()),
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str) -> dict:
    settings = get_settings()
    return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token.",
        )

    try:
        payload = decode_token(credentials.credentials)
        jti = payload.get("jti")
        if jti and db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session has been logged out. Please log in again.",
            )
        user_id = payload.get("id") or payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication token payload.")
        user_id = int(user_id)
    except HTTPException:
        raise
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user no longer exists.",
        )
    return user
