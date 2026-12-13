"""CLI utility to create or promote a FreshCart Admin account in MongoDB."""
import argparse
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from .middleware.auth import hash_password, is_valid_email, validate_password_strength
from .config.database import get_database, init_db


def create_or_promote_admin(name: str, email: str, password: str, phone: str = "") -> str:
    cleaned_email = email.strip().lower()
    cleaned_name = name.strip()
    cleaned_phone = phone.strip()

    if len(cleaned_name) < 2:
        raise ValueError("Name must be at least 2 characters long.")
    if not is_valid_email(cleaned_email):
        raise ValueError("Please provide a valid email address.")
    pwd_err = validate_password_strength(password, cleaned_email, cleaned_name)
    if pwd_err:
        raise ValueError(pwd_err)

    init_db()
    db = get_database()
    now = datetime.now(timezone.utc)
    existing = db.users.find_one({"email": cleaned_email})

    if existing:
        db.users.update_one(
            {"_id": existing["_id"]},
            {
                "$set": {
                    "name": cleaned_name,
                    "phone": cleaned_phone or existing.get("phone", ""),
                    "password_hash": hash_password(password),
                    "role": "admin",
                    "updatedAt": now,
                }
            },
        )
        return f"Updated existing user '{cleaned_email}' to role=admin."

    try:
        db.users.insert_one(
            {
                "name": cleaned_name,
                "email": cleaned_email,
                "phone": cleaned_phone,
                "password_hash": hash_password(password),
                "role": "admin",
                "tokenVersion": 0,
                "createdAt": now,
            }
        )
    except DuplicateKeyError as exc:
        raise ValueError("Email already exists.") from exc
    return f"Created admin user '{cleaned_email}'."


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or promote a FreshCart admin account.")
    parser.add_argument("--name", required=True, help="Full name of the administrator")
    parser.add_argument("--email", required=True, help="Admin email address")
    parser.add_argument("--password", required=True, help="Strong password (min 8 chars)")
    parser.add_argument("--phone", default="", help="Optional 10-digit phone number")
    args = parser.parse_args()
    message = create_or_promote_admin(args.name, args.email, args.password, args.phone)
    print(message)


if __name__ == "__main__":
    main()
