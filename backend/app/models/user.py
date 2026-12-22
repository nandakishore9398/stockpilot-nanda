from typing import TYPE_CHECKING

from sqlalchemy import (
    Integer,
    String,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base


if TYPE_CHECKING:
    from backend.app.models.order import Order
    from backend.app.models.login_otp import LoginOTP
    from backend.app.models.stock_movement import StockMovement


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint(
            "role IN ('admin', 'staff')",
            name="ck_users_role_valid",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="staff",
        server_default="staff",
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="creator"
    )

    login_otps: Mapped[list["LoginOTP"]] = relationship(
        back_populates="user"
    )

    stock_movements: Mapped[list["StockMovement"]] = relationship(
        back_populates="creator"
    )