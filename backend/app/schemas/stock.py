
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StockMovementRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    reason: str = Field(min_length=1, max_length=255)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Reason cannot be empty")

        return value


class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    quantity_change: int
    reason: str
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
