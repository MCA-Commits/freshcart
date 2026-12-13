"""Delivery Address routes."""
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from ..config.database import get_db
from ..controllers import address_controller
from ..middleware.auth import get_current_user
from ..models.schemas import AddressCreateRequest, AddressUpdateRequest

router = APIRouter(prefix="/api/addresses", tags=["Addresses"])


@router.get("")
def get_addresses(
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return address_controller.get_addresses(current_user, db)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return address_controller.create_address(payload, current_user, db)


@router.put("/{address_id}")
def update_address(
    address_id: str,
    payload: AddressUpdateRequest,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return address_controller.update_address(address_id, payload, current_user, db)


@router.patch("/{address_id}/default")
def set_default_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return address_controller.set_default_address(address_id, current_user, db)


@router.delete("/{address_id}")
def delete_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    return address_controller.delete_address(address_id, current_user, db)
