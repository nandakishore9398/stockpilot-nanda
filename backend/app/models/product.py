
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.supplier import Supplier
    from backend.app.models.order_item import OrderItem
    from backend.app.models.stock_movement import StockMovement


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    supplier_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("suppliers.id" , ondelete="RESTRICT"),
        nullable=True,
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    reorder_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    supplier: Mapped["Supplier | None"] = relationship(
        back_populates="products"
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        back_populates="product"
    )

    stock_movements: Mapped[list["StockMovement"]] = relationship(
    back_populates="product",
    passive_deletes="all",
)

    __table_args__ = (
        UniqueConstraint("sku", name="uq_products_sku"),
        CheckConstraint(
            "unit_price > 0",
            name="ck_products_unit_price_positive",
        ),
        CheckConstraint(
            "quantity >= 0",
            name="ck_products_quantity_nonnegative",
        ),
        CheckConstraint(
            "reorder_level >= 0",
            name="ck_products_reorder_level_nonnegative",
        ),
    )
