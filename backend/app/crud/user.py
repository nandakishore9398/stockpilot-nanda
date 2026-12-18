
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.user import User


def create_user(db: Session, user_data: dict):
    user = User(**user_data)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_all_users(db: Session):
    return db.scalars(select(User)).all()


def get_user_by_id(db: Session, user_id: int):
    return db.get(User, user_id)


def update_user(db: Session, user: User, update_data: dict):
    try:
        for key, value in update_data.items():
            setattr(user, key, value)

        db.commit()
        db.refresh(user)
        return user
    except Exception:
        db.rollback()
        raise


def delete_user(db: Session, user: User):
    try:
        db.delete(user)
        db.commit()
    except Exception:
        db.rollback()
        raise
