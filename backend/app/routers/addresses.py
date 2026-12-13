import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.database import Database

from ..auth import get_current_user
from ..database import get_db, parse_object_id
from ..schemas import AddressCreateRequest, AddressUpdateRequest
from ..services.order_service import format_address, validate_mandatory_address_fields

router = APIRouter(prefix="/api/addresses", tags=["Addresses"])
PHONE_REGEX = re.compile(r"^[0-9]{10}$")
POSTAL_REGEX = re.compile(r"^[0-9]{5,6}$")


def validate_phone_and_postal(phone: str, postal_code: str) -> None:
    if not PHONE_REGEX.fullmatch(re.sub(r"\s+", "", phone or "")):
        raise HTTPException(
            status_code=400, detail="Phone number must be a valid 10-digit number."
        )
    if not POSTAL_REGEX.fullmatch((postal_code or "").strip()):
        raise HTTPException(
            status_code=400, detail="Postal code must be a valid 5 or 6-digit code."
        )


def _clean_address(payload: dict) -> dict:
    cleaned = {
        "label": (payload.get("label") or "Home").strip(),
        "fullName": (payload.get("fullName") or "").strip(),
        "phone": (payload.get("phone") or "").strip(),
        "street": (payload.get("street") or "").strip(),
        "landmark": (payload.get("landmark") or "").strip(),
        "city": (payload.get("city") or "").strip(),
        "state": (payload.get("state") or "").strip(),
        "postalCode": (payload.get("postalCode") or "").strip(),
        "isDefault": bool(payload.get("isDefault", False)),
    }
    missing = validate_mandatory_address_fields(cleaned)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required address fields: {', '.join(missing)}",
        )
    validate_phone_and_postal(cleaned["phone"], cleaned["postalCode"])
    return cleaned


@router.get("")
def get_addresses(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    addresses = db.addresses.find({"userId": current_user["_id"]}).sort([
        ("isDefault", -1),
        ("updatedAt", -1),
    ])
    return {"success": True, "addresses": [format_address(address) for address in addresses]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    cleaned = _clean_address(payload.model_dump())
    user_id = current_user["_id"]
    if db.addresses.count_documents({"userId": user_id}) == 0:
        cleaned["isDefault"] = True
    if cleaned["isDefault"]:
        db.addresses.update_many(
            {"userId": user_id}, {"$set": {"isDefault": False}}
        )

    now = datetime.now(timezone.utc)
    address = {
        **cleaned,
        "userId": user_id,
        "createdAt": now,
        "updatedAt": now,
    }
    address["_id"] = db.addresses.insert_one(address).inserted_id
    return {
        "success": True,
        "message": "Delivery address saved.",
        "address": format_address(address),
    }


@router.put("/{address_id}")
def update_address(
    address_id: str,
    payload: AddressUpdateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_id = parse_object_id(address_id, "address ID")
    address = db.addresses.find_one(
        {"_id": parsed_id, "userId": current_user["_id"]}
    )
    if not address:
        raise HTTPException(status_code=404, detail="Delivery address not found.")

    merged = _clean_address({
        **address,
        **{
            key: value
            for key, value in payload.model_dump(exclude_unset=True).items()
            if value is not None
        },
    })
    if merged["isDefault"]:
        db.addresses.update_many(
            {"userId": current_user["_id"], "_id": {"$ne": parsed_id}},
            {"$set": {"isDefault": False}},
        )
    db.addresses.update_one(
        {"_id": parsed_id},
        {"$set": {**merged, "updatedAt": datetime.now(timezone.utc)}},
    )
    address.update(merged)
    return {
        "success": True,
        "message": "Delivery address updated.",
        "address": format_address(address),
    }


@router.patch("/{address_id}/default")
def set_default_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_id = parse_object_id(address_id, "address ID")
    address = db.addresses.find_one(
        {"_id": parsed_id, "userId": current_user["_id"]}
    )
    if not address:
        raise HTTPException(status_code=404, detail="Delivery address not found.")
    db.addresses.update_many(
        {"userId": current_user["_id"], "_id": {"$ne": parsed_id}},
        {"$set": {"isDefault": False}},
    )
    db.addresses.update_one(
        {"_id": parsed_id},
        {"$set": {"isDefault": True, "updatedAt": datetime.now(timezone.utc)}},
    )
    address["isDefault"] = True
    return {
        "success": True,
        "message": "Default delivery address updated.",
        "address": format_address(address),
    }


@router.delete("/{address_id}")
def delete_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    parsed_id = parse_object_id(address_id, "address ID")
    address = db.addresses.find_one_and_delete(
        {"_id": parsed_id, "userId": current_user["_id"]}
    )
    if not address:
        raise HTTPException(status_code=404, detail="Delivery address not found.")
    if address.get("isDefault"):
        replacement = db.addresses.find_one(
            {"userId": current_user["_id"]}, sort=[("updatedAt", -1)]
        )
        if replacement:
            db.addresses.update_one(
                {"_id": replacement["_id"]}, {"$set": {"isDefault": True}}
            )
    return {"success": True, "message": "Delivery address deleted."}
