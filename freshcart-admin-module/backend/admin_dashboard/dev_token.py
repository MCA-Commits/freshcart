"""Writes a 12-hour admin token to frontend/.env.local, so you can test before Member 1's login exists."""
from datetime import datetime, timedelta, timezone

import jwt

from .config import BACKEND_DIR, jwt_secret

token = jwt.encode({"sub": "dev-admin", "role": "admin",
                    "exp": datetime.now(timezone.utc) + timedelta(hours=12)},
                   jwt_secret(), algorithm="HS256")
env_file = BACKEND_DIR.parent / "frontend" / ".env.local"
env_file.write_text(f"VITE_DEV_TOKEN={token}\n")
print(f"Wrote dev admin token to {env_file}")
