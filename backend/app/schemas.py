from typing import Optional
from pydantic import BaseModel, Field


class AddCartItemRequest(BaseModel):
    productId: int
    quantity: int = Field(default=1)


class UpdateCartQuantityRequest(BaseModel):
    quantity: int


class ApplyCouponRequest(BaseModel):
    code: str


class AddressCreateRequest(BaseModel):
    label: str = "Home"
    fullName: str
    phone: str
    street: Optional[str] = None
    line1: Optional[str] = None
    landmark: Optional[str] = ""
    line2: Optional[str] = None
    city: str
    state: str
    postalCode: Optional[str] = None
    pincode: Optional[str] = None
    isDefault: bool = False


class AddressUpdateRequest(BaseModel):
    label: Optional[str] = None
    fullName: Optional[str] = None
    phone: Optional[str] = None
    street: Optional[str] = None
    line1: Optional[str] = None
    landmark: Optional[str] = None
    line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    pincode: Optional[str] = None
    isDefault: Optional[bool] = None


class PlaceOrderRequest(BaseModel):
    addressId: Optional[int] = None
    paymentMethod: str
    upiId: Optional[str] = None
    idempotencyKey: Optional[str] = None


class RegisterRequest(BaseModel):
    name: str
    email: str
    phone: Optional[str] = ""
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str
