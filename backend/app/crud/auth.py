
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.models.login_otp import LoginOTP


def get_user_by_email(db: Session, email: str):
    normalized_email = email.strip().lower()

    return (
        db.query(User)
        .filter(User.email == normalized_email)
        .first()
    )


def create_user(db: Session, user_data: dict):

    user = User(**user_data)

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user_by_id(db: Session, user_id: int):
    return (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )


# OTP database operations


def create_login_otp(
    db: Session,
    user_id: int,
    otp_hash: str,
    expires_at
):
    try:
        # Lock the user's row to serialize OTP issuance.
        user = (
            db.query(User)
            .filter(User.id == user_id)
            .with_for_update()
            .first()
        )

        if user is None:
            raise ValueError("User not found")

        # Invalidate previously issued unused OTPs.
        db.query(LoginOTP).filter(
            LoginOTP.user_id == user_id,
            LoginOTP.used.is_(False)
        ).update(
            {"used": True},
            synchronize_session=False
        )

        # Create the new OTP record.
        otp_record = LoginOTP(
            user_id=user_id,
            otp_hash=otp_hash,
            expires_at=expires_at
        )

        db.add(otp_record)
        db.commit()
        db.refresh(otp_record)

        return otp_record

    except Exception:
        db.rollback()
        raise



def get_latest_login_otp(db: Session, user_id: int):
    return (
        db.query(LoginOTP)
        .filter(
            LoginOTP.user_id == user_id,
            LoginOTP.used.is_(False)
        )
        .order_by(LoginOTP.id.desc())
        .with_for_update()
        .first()
    )