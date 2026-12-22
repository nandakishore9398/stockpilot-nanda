from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic import BaseModel, ConfigDict, Field, field_validator


MovementType = Literal["IN", "OUT", "ADJUSTMENT"]


class StockMovementRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    reason: str = Field(min_length=1, max_length=255)
    supplier_id: int | None = Field(default=None, gt=0)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Reason cannot be empty")
        return value


class StockMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    movement_type: MovementType
    quantity: int = Field(ge=0)
    reason: str = Field(min_length=1, max_length=255)
    supplier_id: int | None = Field(default=None, gt=0)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Reason cannot be empty")
        return value
    
    @model_validator(mode="after")
    def validate_quantity(self):
        if self.movement_type in ("IN", "OUT") and self.quantity <= 0:
            raise ValueError(
                f"{self.movement_type} quantity must be greater than zero"
            )
        return self


class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    supplier_id: int | None
    movement_type: MovementType
    quantity_change: int
    reason: str
    notes: str | None
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)