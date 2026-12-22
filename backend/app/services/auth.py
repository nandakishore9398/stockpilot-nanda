
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.crud import auth as auth_crud
from backend.app.schemas.auth import UserRegister
from datetime import datetime, timezone

from backend.app.core.config import settings
from backend.app.core.security import create_access_token, verify_otp

from backend.app.core.security import (
    hash_password,
    verify_password,
    generate_otp,
    hash_otp,
    get_otp_expiry,
    send_mock_sms
)


def register_user(db: Session, user_data: UserRegister):
    normalized_email = user_data.email.strip().lower()

    existing_user = auth_crud.get_user_by_email(
        db,
        normalized_email,
    )

    if existing_user:
        raise ValueError("Email is already registered")

    user_details = {
        "name": user_data.name,
        "email": normalized_email,
        "password_hash": hash_password(user_data.password),
        "role": "staff",
    }

    try:
        return auth_crud.create_user(db, user_details)

    except IntegrityError as error:
        db.rollback()

        # Identify the exact PostgreSQL constraint that failed.
        original_error = error.orig
        diagnostic = getattr(original_error, "diag", None)
        constraint_name = getattr(
            diagnostic,
            "constraint_name",
            None,
        )

        if constraint_name == "uq_users_email":
            raise ValueError(
                "Email is already registered"
            ) from error

        # Do not hide unrelated database integrity errors.
        raise

def login_user(db: Session, email: str, password: str):
    email = email.strip().lower()

    # Keep the rest of your existing login_user function unchanged.
    # 1. Find user
    user = auth_crud.get_user_by_email(db, email)

    # 2. Verify credentials
    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")

    # 3. Generate OTP
    otp = generate_otp()

    # 4. Hash OTP
    otp_hash = hash_otp(otp)

    # 5. Store OTP hash and expiry
    auth_crud.create_login_otp(
        db=db,
        user_id=user.id,
        otp_hash=otp_hash,
        expires_at=get_otp_expiry()
    )

    # 6. Send development mock SMS
    send_mock_sms(user.email, otp)

    # 7. Do NOT generate JWT here
    return {
        "otp_required": True,
        "message": "OTP sent successfully. Verify OTP to complete login."
    }


def verify_login_otp(db: Session, email: str, otp: str):

    # 1. Find user
    user = auth_crud.get_user_by_email(db, email)

    if not user:
        raise ValueError("Invalid or expired OTP")

    # 2. Retrieve and lock the latest unused OTP
    otp_record = auth_crud.get_latest_login_otp(
        db,
        user.id
    )

    if not otp_record:
        raise ValueError("Invalid or expired OTP")

    # 3. Check expiration
    now = datetime.now(timezone.utc)

    if otp_record.expires_at <= now:
        otp_record.used = True
        db.commit()
        raise ValueError("Invalid or expired OTP")

    # 4. Check attempt limit
    if otp_record.attempts >= settings.OTP_MAX_ATTEMPTS:
        otp_record.used = True
        db.commit()
        raise ValueError("Maximum OTP attempts exceeded")

    # 5. Verify OTP
    if not verify_otp(otp, otp_record.otp_hash):

        otp_record.attempts += 1

        if otp_record.attempts >= settings.OTP_MAX_ATTEMPTS:
            otp_record.used = True

        db.commit()

        raise ValueError("Invalid or expired OTP")

    # 6. Mark OTP as used before issuing JWT
    otp_record.used = True
    db.commit()

    # 7. Successful verification: issue JWT
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
