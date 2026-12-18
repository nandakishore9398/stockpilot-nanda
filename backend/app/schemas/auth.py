
from pydantic import BaseModel, EmailStr, ConfigDict
from pydantic import Field

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class OTPChallengeResponse(BaseModel):
    otp_required: bool = True
    message: str


class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(
        pattern=r"^[0-9]{6}$",
        description="Six-digit login OTP"
    )