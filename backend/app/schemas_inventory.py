from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


def _clean_image_url(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    cleaned = value.strip()
    if cleaned.startswith(("https://", "http://")):
        return cleaned
    supported_uploads = (
        "data:image/png;base64,",
        "data:image/jpeg;base64,",
        "data:image/webp;base64,",
    )
    if not cleaned.startswith(supported_uploads):
        raise ValueError("Image must be an HTTP(S) URL or PNG, JPEG, or WebP upload")
    return cleaned


class CategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=1000)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category name cannot be blank")
        return cleaned


class CategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=1000)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category name cannot be blank")
        return cleaned


class CategoryRead(BaseModel):
    id: str
    name: str
    description: str
    is_active: bool
    created_at: datetime


class InventoryProductCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    image_url: str | None = Field(default=None, max_length=3_000_000)
    category_id: str | None = None
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    expiry_date: date | None = None

    @field_validator("sku")
    @classmethod
    def clean_sku(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("SKU cannot be blank")
        return cleaned

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Product name cannot be blank")
        return cleaned

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, value: str | None) -> str | None:
        return _clean_image_url(value)


class InventoryProductUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sku: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    image_url: str | None = Field(default=None, max_length=3_000_000)
    category_id: str | None = None
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    low_stock_threshold: int | None = Field(default=None, ge=0)
    expiry_date: date | None = None
    is_active: bool | None = None

    @field_validator("sku")
    @classmethod
    def clean_sku(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("SKU cannot be blank")
        return cleaned

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Product name cannot be blank")
        return cleaned

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, value: str | None) -> str | None:
        return _clean_image_url(value)


class InventoryProductRead(BaseModel):
    id: str
    sku: str
    name: str
    description: str
    image_url: str | None
    category_id: str | None
    price: Decimal
    quantity: int
    low_stock_threshold: int
    expiry_date: date | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def is_available(self) -> bool:
        return (
            self.is_active
            and self.quantity > 0
            and (self.expiry_date is None or self.expiry_date >= date.today())
        )


class StockAdjustment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantity_change: int
    reason: str = Field(min_length=1, max_length=240)

    @field_validator("quantity_change")
    @classmethod
    def reject_zero_change(cls, value: int) -> int:
        if value == 0:
            raise ValueError("Quantity change must not be zero")
        return value

    @field_validator("reason")
    @classmethod
    def clean_reason(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Adjustment reason cannot be blank")
        return cleaned


class StockMovementRead(BaseModel):
    id: str
    product_id: str | None
    product_name: str
    quantity_change: int
    reason: str
    actor: str
    created_at: datetime
