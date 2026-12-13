from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    phone: str = Field(default="", max_length=20)


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    phone: str = Field(default="", max_length=20)


class ChangePasswordRequest(BaseModel):
    currentPassword: str
    newPassword: str = Field(min_length=8)


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    password: str = Field(min_length=8)


class PasswordStrengthRequest(BaseModel):
    password: str = ""
    email: str = ""
    name: str = ""


PRODUCT_CATEGORIES = {
    "Fruits",
    "Vegetables",
    "Dairy",
    "Bakery",
    "Beverages",
    "Snacks",
    "Pantry",
}


class ProductCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sku: Optional[str] = Field(default=None, max_length=64)
    productName: str = Field(min_length=1, max_length=120)
    category: str
    description: str = Field(max_length=2000)
    price: float = Field(ge=0, allow_inf_nan=False)
    stock: int = Field(ge=0)
    unit: str = Field(default="1 unit", max_length=50)
    lowStockThreshold: int = Field(default=5, ge=0)
    expiryDate: Optional[datetime] = None
    isActive: bool = True
    image: str = Field(default="", max_length=3_000_000)

    @field_validator("productName", "description", "image", "sku", "unit")
    @classmethod
    def trim_text(cls, value):
        return value.strip() if value is not None else value

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value):
        if value is None:
            return None
        normalized = value.strip().upper()
        return normalized or None

    @field_validator("productName")
    @classmethod
    def require_product_name(cls, value):
        if not value.strip():
            raise ValueError("Product name is required.")
        return value

    @field_validator("category")
    @classmethod
    def validate_category(cls, value):
        normalized = value.strip().casefold()
        for category in PRODUCT_CATEGORIES:
            if normalized == category.casefold():
                return category
        raise ValueError("Category must be a supported grocery category.")


class ProductUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sku: Optional[str] = Field(default=None, max_length=64)
    productName: Optional[str] = Field(default=None, min_length=1, max_length=120)
    category: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=2000)
    price: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    stock: Optional[int] = Field(default=None, ge=0)
    unit: Optional[str] = Field(default=None, max_length=50)
    lowStockThreshold: Optional[int] = Field(default=None, ge=0)
    expiryDate: Optional[datetime] = None
    isActive: Optional[bool] = None
    image: Optional[str] = Field(default=None, max_length=3_000_000)

    @field_validator("productName", "description", "image", "sku", "unit")
    @classmethod
    def trim_optional_text(cls, value):
        return value.strip() if value is not None else value

    @field_validator("sku")
    @classmethod
    def normalize_optional_sku(cls, value):
        if value is None:
            return None
        normalized = value.strip().upper()
        return normalized or None

    @field_validator("productName")
    @classmethod
    def require_optional_product_name(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Product name is required.")
        return value

    @field_validator("category")
    @classmethod
    def validate_optional_category(cls, value):
        if value is None:
            return value
        normalized = value.strip().casefold()
        for category in PRODUCT_CATEGORIES:
            if normalized == category.casefold():
                return category
        raise ValueError("Category must be a supported grocery category.")


class CancelOrderRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class UpdateOrderStatusRequest(BaseModel):
    status: str
    description: Optional[str] = None
