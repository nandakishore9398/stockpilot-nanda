
from pydantic import BaseModel, Field, field_validator, ConfigDict
from decimal import Decimal
import re


class ProductCreate(BaseModel):
    sku: str
    name: str
    unit_price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    reorder_level: int = Field(ge=0)
    supplier_id: int | None = None

    @field_validator("sku", "name")
    @classmethod
    def trim_whitespace(cls, value: str) -> str:
        return value.strip()

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Z]{3}-[0-9]{4}", value):
            raise ValueError("SKU must follow ABC-1234 format")
        return value

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value:
            raise ValueError("Product name cannot be empty")
        return value


class ProductUpdate(BaseModel):
    sku: str
    name: str
    unit_price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    reorder_level: int = Field(ge=0)
    supplier_id: int | None = None

    @field_validator("sku", "name")
    @classmethod
    def trim_whitespace(cls, value: str) -> str:
        return value.strip()

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Z]{3}-[0-9]{4}", value):
            raise ValueError("SKU must follow ABC-1234 format")
        return value

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value:
            raise ValueError("Product name cannot be empty")
        return value


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    unit_price: Decimal
    quantity: int
    reorder_level: int
    supplier_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class ProductPaginatedResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    size: int
