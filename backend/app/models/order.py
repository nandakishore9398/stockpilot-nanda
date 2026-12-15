from datetime import datetime
from decimal import Decimal
from backend.app.models.base import Base
from sqlalchemy import Integer , String , Numeric , ForeignKey ,DateTime , func
from sqlalchemy.orm import Mapped , mapped_column , relationship

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.app.models.user import User
    from backend.app.models.order_item import OrderItem

class Order(Base) :
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String, nullable=False)
    status : Mapped[str] = mapped_column(String , nullable=False ,default= "pending")
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    created_at : Mapped[datetime] = mapped_column(DateTime,nullable=False , server_default=func.now())
    creator : Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order")