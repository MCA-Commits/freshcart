from typing import Optional

from pydantic import BaseModel, Field


class AddCartItemRequest(BaseModel):
    productId: str
    quantity: int = Field(default=1, ge=1)


class UpdateCartQuantityRequest(BaseModel):
    quantity: int = Field(ge=1)


class ApplyCouponRequest(BaseModel):
    code: str


class AddressCreateRequest(BaseModel):
    label: str = "Home"
    fullName: str
    phone: str
    street: str
    landmark: str = ""
    city: str
    state: str
    postalCode: str
    isDefault: bool = False


class AddressUpdateRequest(BaseModel):
    label: Optional[str] = None
    fullName: Optional[str] = None
    phone: Optional[str] = None
    street: Optional[str] = None
    landmark: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    isDefault: Optional[bool] = None


class PlaceOrderRequest(BaseModel):
    addressId: Optional[str] = None
    paymentMethod: str
    upiId: Optional[str] = None
    idempotencyKey: Optional[str] = None


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: str
    password: str


class CancelOrderRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class UpdateOrderStatusRequest(BaseModel):
    status: str
    description: Optional[str] = None
