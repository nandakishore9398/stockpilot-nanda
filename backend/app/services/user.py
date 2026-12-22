from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.crud import user as user_crud
from backend.app.crud import auth as auth_crud
from backend.app.core.security import hash_password


def _is_duplicate_email_error(error: IntegrityError) -> bool:
    diagnostic = getattr(error.orig, "diag", None)
    constraint_name = getattr(
        diagnostic,
        "constraint_name",
        None,
    )
    return constraint_name == "uq_users_email"


def create_user(db: Session, user_data):
    data = user_data.model_dump()

    data["email"] = data["email"].strip().lower()

    if auth_crud.get_user_by_email(db, data["email"]):
        raise ValueError("Email is already registered")

    data["password_hash"] = hash_password(data.pop("password"))

    try:
        return user_crud.create_user(db, data)

    except IntegrityError as error:
        db.rollback()

        if _is_duplicate_email_error(error):
            raise ValueError(
                "Email is already registered"
            ) from error

        raise


def get_all_users(db: Session):
    return user_crud.get_all_users(db)


def get_user_by_id(db: Session, user_id: int):
    user = user_crud.get_user_by_id(db, user_id)

    if user is None:
        raise LookupError("User not found")

    return user


def update_user(db: Session, user_id: int, update_data):
    user = get_user_by_id(db, user_id)

    data = update_data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    )

    if not data:
        raise ValueError("No update fields provided")

    if "email" in data:
        data["email"] = data["email"].strip().lower()

        existing = auth_crud.get_user_by_email(
            db,
            data["email"],
        )

        if existing and existing.id != user_id:
            raise ValueError("Email is already registered")

    if data.get("password"):
        data["password_hash"] = hash_password(
            data.pop("password")
        )
    else:
        data.pop("password", None)

    try:
        return user_crud.update_user(db, user, data)

    except IntegrityError as error:
        db.rollback()

        if _is_duplicate_email_error(error):
            raise ValueError(
                "Email is already registered"
            ) from error

        raise


def delete_user(db: Session, user_id: int, current_user_id: int):
    user = get_user_by_id(db, user_id)

    if user.id == current_user_id:
        raise ValueError("You cannot delete your own account")

    if user.orders or user.stock_movements or user.login_otps:
        raise ValueError(
            "Cannot delete a user with existing related records"
        )

    user_crud.delete_user(db, user)