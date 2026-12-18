
from decimal import Decimal
from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator,
)


# Order item input
class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


# Order creation input
class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    items: list[OrderItemCreate] = Field(min_length=1)

    @field_validator("customer_name")
    @classmethod
    def validate_customer_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Customer name cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_unique_products(self):
        product_ids = [item.product_id for item in self.items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate products are not allowed")

        return self


# Order update input
class OrderUpdate(BaseModel):
    customer_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    items: list[OrderItemCreate] | None = Field(
        default=None,
        min_length=1
    )

    @field_validator("customer_name")
    @classmethod
    def validate_customer_name(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Customer name cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_update(self):
        if self.customer_name is None and self.items is None:
            raise ValueError("At least one field must be provided")

        if self.items is not None:
            product_ids = [item.product_id for item in self.items]

            if len(product_ids) != len(set(product_ids)):
                raise ValueError("Duplicate products are not allowed")

        return self


# Order item response
class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    price: Decimal

    model_config = ConfigDict(from_attributes=True)


# Order response
class OrderResponse(BaseModel):
    id: int
    customer_name: str
    status: str
    total: Decimal
    created_by: int
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
