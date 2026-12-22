from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Integer, String, DateTime, func
from sqlalchemy.orm import relationship, mapped_column, Mapped

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.product import Product
    from backend.app.models.stock_movement import StockMovement


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    phone: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    address: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    products: Mapped[list["Product"]] = relationship(
    back_populates="supplier",
    passive_deletes="all",
    )

    stock_movements: Mapped[list["StockMovement"]] = relationship(
    back_populates="supplier",
    passive_deletes="all",
    )