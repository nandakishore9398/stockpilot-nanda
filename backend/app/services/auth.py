
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.crud import auth as auth_crud
from backend.app.schemas.auth import UserRegister
from backend.app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


def register_user(db: Session, user_data: UserRegister):

    existing_user = auth_crud.get_user_by_email(
        db, user_data.email
    )

    if existing_user:
        raise ValueError("Email is already registered")

    user_details = {
        "name": user_data.name,
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "role": "user"
    }

    try:
        return auth_crud.create_user(db, user_details)

    except IntegrityError as error:
        db.rollback()

        # Handles duplicate-email race conditions
        existing_user = auth_crud.get_user_by_email(
            db, user_data.email
        )

        if existing_user:
            raise ValueError(
                "Email is already registered"
            ) from error

        raise


def login_user(db: Session, email: str, password: str):

    user = auth_crud.get_user_by_email(db, email)

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
