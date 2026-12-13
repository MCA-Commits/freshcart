"""Admin-only access. Login itself belongs to Member 1; this only verifies their JWT.

Expected token: HS256, signed with JWT_SECRET, containing "sub", "role" and "exp".
"""
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import jwt_secret

bearer = HTTPBearer(auto_error=False)


def require_admin(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(401, "Login required")
    try:
        claims = jwt.decode(creds.credentials, jwt_secret(), algorithms=["HS256"],
                            options={"require": ["exp", "sub"]})
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    if claims.get("role") != "admin":
        raise HTTPException(403, "Admin access only")
    return claims
