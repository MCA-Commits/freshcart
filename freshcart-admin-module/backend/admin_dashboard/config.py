"""Settings. In the integrated app, set DATABASE_URL and JWT_SECRET to the team's values."""
import os
import secrets
from pathlib import Path
from zoneinfo import ZoneInfo

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'freshcart_dev.db').as_posix()}")

# Report days, weeks and months follow this time zone. Timestamps are stored in UTC.
LOCAL_TZ = ZoneInfo("Asia/Kolkata")
ACTIVE_DAYS = 30


def jwt_secret() -> str:
    """Team secret from the environment, else a random one kept in a local, git-ignored file."""
    if os.getenv("JWT_SECRET"):
        return os.environ["JWT_SECRET"]
    path = BACKEND_DIR / ".dev_secret"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()
