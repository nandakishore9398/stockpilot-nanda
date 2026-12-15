from backend.app.models.base import Base 
from decimal import Decimal
from sqlalchemy import Integer , String , Numeric , ForeignKey
from sqlalchemy.orm import mapped_column , Mapped , relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.app.models.supplier import Supplier
    from backend.app.models.order_item import OrderItem
    from backend.app.models.stock_movement import StockMovement

class Product(Base) :
    __tablename__ = "products"

    id : Mapped[int] = mapped_column(Integer , primary_key= True)
    sku : Mapped[str] = mapped_column(String(100) , nullable= False)
    name : Mapped[str] = mapped_column(String(100) , nullable= False)
    supplier_id : Mapped[int | None] = mapped_column(Integer , ForeignKey("suppliers.id") ,nullable= True)
    unit_price : Mapped[Decimal] = mapped_column(Numeric(10,2) , nullable=False)
    quantity : Mapped[int | None] = mapped_column(Integer , nullable=True)
    reorder_level : Mapped[int] = mapped_column(Integer , nullable= False , default= 0)

    supplier: Mapped["Supplier | None"] = relationship(back_populates="products")

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product")

    stock_movements: Mapped[list["StockMovement"]] = relationship(back_populates="product")




# id	int	Integer	Primary Key
# sku	str	String	NOT NULL
# name	str	String	NOT NULL
# supplier_id	int or None	Integer	Nullable, Foreign Key
# unit_price	Decimal	Numeric	NOT NULL
# quantity	int or None	Integer	Nullable
# reorder_level	int	Integer	NOT NULL, default 0