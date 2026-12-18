
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from backend.app.core.security import decode_access_token
from backend.app.db.dependencies import get_db
from backend.app.crud import auth as auth_crud

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/verify-otp")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))

        if user_id <= 0:
            raise credentials_exception

    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    user = auth_crud.get_user_by_id(db, user_id)

    if user is None:
        raise credentials_exception

    return user


ALLOWED_ROLES = {"admin", "staff"}


def require_roles(*allowed_roles: str):

    if not allowed_roles:
        raise ValueError("At least one role must be specified")

    if not set(allowed_roles).issubset(ALLOWED_ROLES):
        raise ValueError("Invalid role specified")

    def role_checker(
        current_user=Depends(get_current_user)
    ):

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )

        return current_user

    return role_checker