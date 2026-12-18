
import hashlib
import hmac
import logging
import secrets

from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from jose import jwt

from backend.app.core.config import settings


# Logger
logger = logging.getLogger(__name__)


# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return pwd_context.verify(
        plain_password,
        hashed_password
    )


# JWT utilities
def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )


# OTP utilities

def generate_otp() -> str:
    """
    Generate a cryptographically secure six-digit OTP.
    """
    return f"{secrets.randbelow(1_000_000):06d}"


def _get_otp_hmac_key() -> bytes:
    """
    Derive a dedicated OTP hashing key from SECRET_KEY.
    """
    return hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        b"stockpilot:login-otp:hmac-key:v1",
        hashlib.sha256
    ).digest()


def hash_otp(otp: str) -> str:
    """
    Generate an HMAC-SHA256 hash of the OTP.
    """
    if not isinstance(otp, str) or len(otp) != 6 or not otp.isdigit():
        raise ValueError("OTP must contain exactly six digits.")

    return hmac.new(
        _get_otp_hmac_key(),
        otp.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def verify_otp(otp: str, stored_hash: str) -> bool:
    """
    Verify an OTP using constant-time comparison.
    """
    if not isinstance(otp, str) or len(otp) != 6 or not otp.isdigit():
        return False

    if not isinstance(stored_hash, str):
        return False

    return hmac.compare_digest(
        hash_otp(otp),
        stored_hash
    )


def get_otp_expiry() -> datetime:
    """
    Return the UTC expiration time for an OTP.
    """
    return datetime.now(timezone.utc) + timedelta(
        minutes=settings.OTP_EXPIRE_MINUTES
    )


# Development-only mock SMS

def send_mock_sms(recipient: str, otp: str) -> None:
    """
    Development-only mock SMS.
    """

    if not settings.DEBUG:
        raise RuntimeError(
            "Mock SMS is disabled outside development."
        )

    sms_logger = logging.getLogger("uvicorn.error")

    sms_logger.warning(
        "DEVELOPMENT MOCK SMS | Recipient: %s | OTP: %s",
        recipient,
        otp
    )