
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class SupplierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str | None = None
    email: EmailStr | None = None


class SupplierUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = None
    email: EmailStr | None = None


class SupplierResponse(BaseModel):
    id: int
    name: str
    phone: str | None
    email: str | None

    model_config = ConfigDict(from_attributes=True)
