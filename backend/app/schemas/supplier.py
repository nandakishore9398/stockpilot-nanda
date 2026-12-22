from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    ConfigDict,
    Field,
    field_validator,
)


class SupplierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str | None = None
    email: EmailStr | None = None
    address: str = Field(min_length=1, max_length=255)

    @field_validator("name", "address")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value


class SupplierUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = Field(default=None, min_length=1, max_length=255)

    @field_validator("name", "address")
    @classmethod
    def validate_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value


class SupplierResponse(BaseModel):
    id: int
    name: str
    phone: str | None
    email: str | None
    address: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)