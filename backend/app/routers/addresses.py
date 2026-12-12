import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import Address, User
from ..schemas import AddressCreateRequest, AddressUpdateRequest
from ..services.order_service import format_address, validate_mandatory_address_fields

router = APIRouter(prefix="/api/addresses", tags=["Addresses"])

PHONE_REGEX = re.compile(r"^[0-9]{10}$")
POSTAL_REGEX = re.compile(r"^[0-9]{5,6}$")


def validate_phone_and_postal(phone: str, postal_code: str) -> None:
    clean_phone = re.sub(r"\s+", "", phone or "")
    if not PHONE_REGEX.match(clean_phone):
        raise HTTPException(
            status_code=400, detail="Phone number must be a valid 10-digit number."
        )
    clean_postal = (postal_code or "").strip()
    if not POSTAL_REGEX.match(clean_postal):
        raise HTTPException(
            status_code=400, detail="Postal code must be a valid 5 or 6-digit code."
        )


@router.get("")
def get_addresses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    addresses = (
        db.query(Address)
        .filter(Address.user_id == current_user.id)
        .order_by(Address.is_default.desc(), Address.updated_at.desc())
        .all()
    )
    return {"success": True, "addresses": [format_address(a) for a in addresses]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cleaned = {
        "label": (payload.label or "Home").strip(),
        "fullName": payload.fullName.strip(),
        "phone": payload.phone.strip(),
        "street": payload.street.strip(),
        "landmark": (payload.landmark or "").strip(),
        "city": payload.city.strip(),
        "state": payload.state.strip(),
        "postalCode": payload.postalCode.strip(),
        "isDefault": bool(payload.isDefault),
    }

    missing = validate_mandatory_address_fields(cleaned)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required address fields: {', '.join(missing)}",
        )

    validate_phone_and_postal(cleaned["phone"], cleaned["postalCode"])

    existing_count = db.query(Address).filter(Address.user_id == current_user.id).count()
    if existing_count == 0:
        cleaned["isDefault"] = True

    if cleaned["isDefault"]:
        db.query(Address).filter(Address.user_id == current_user.id).update(
            {Address.is_default: False}, synchronize_session=False
        )

    address = Address(
        user_id=current_user.id,
        label=cleaned["label"],
        full_name=cleaned["fullName"],
        phone=cleaned["phone"],
        street=cleaned["street"],
        landmark=cleaned["landmark"],
        city=cleaned["city"],
        state=cleaned["state"],
        postal_code=cleaned["postalCode"],
        is_default=cleaned["isDefault"],
    )
    db.add(address)
    db.commit()
    db.refresh(address)

    return {
        "success": True,
        "message": "Delivery address saved.",
        "address": format_address(address),
    }


@router.put("/{address_id}")
def update_address(
    address_id: int,
    payload: AddressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    address = (
        db.query(Address)
        .filter(Address.id == address_id, Address.user_id == current_user.id)
        .first()
    )
    if not address:
        raise HTTPException(status_code=404, detail="Delivery address not found.")

    merged = {
        "label": (payload.label if payload.label is not None else address.label).strip(),
        "fullName": (
            payload.fullName if payload.fullName is not None else address.full_name
        ).strip(),
        "phone": (payload.phone if payload.phone is not None else address.phone).strip(),
        "street": (payload.street if payload.street is not None else address.street).strip(),
        "landmark": (
            payload.landmark if payload.landmark is not None else address.landmark
        ).strip(),
        "city": (payload.city if payload.city is not None else address.city).strip(),
        "state": (payload.state if payload.state is not None else address.state).strip(),
        "postalCode": (
            payload.postalCode if payload.postalCode is not None else address.postal_code
        ).strip(),
        "isDefault": (
            bool(payload.isDefault)
            if payload.isDefault is not None
            else address.is_default
        ),
    }

    missing = validate_mandatory_address_fields(merged)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required address fields: {', '.join(missing)}",
        )

    validate_phone_and_postal(merged["phone"], merged["postalCode"])

    if merged["isDefault"]:
        db.query(Address).filter(
            Address.user_id == current_user.id, Address.id != address.id
        ).update({Address.is_default: False}, synchronize_session=False)

    address.label = merged["label"]
    address.full_name = merged["fullName"]
    address.phone = merged["phone"]
    address.street = merged["street"]
    address.landmark = merged["landmark"]
    address.city = merged["city"]
    address.state = merged["state"]
    address.postal_code = merged["postalCode"]
    address.is_default = merged["isDefault"]

    db.commit()
    db.refresh(address)
    return {
        "success": True,
        "message": "Delivery address updated.",
        "address": format_address(address),
    }


@router.delete("/{address_id}")
def delete_address(
    address_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    deleted = (
        db.query(Address)
        .filter(Address.id == address_id, Address.user_id == current_user.id)
        .delete(synchronize_session=False)
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Delivery address not found.")
    db.commit()
    return {"success": True, "message": "Delivery address deleted."}
