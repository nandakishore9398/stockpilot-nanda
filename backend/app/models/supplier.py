from backend.app.models.base import Base
from sqlalchemy import Integer,String , Numeric
from sqlalchemy.orm import relationship, mapped_column ,Mapped
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.app.models.product import Product
    
class Supplier (Base) :

    __tablename__ = "suppliers" 

    id : Mapped[int] = mapped_column(Integer , primary_key= True)
    name : Mapped[str] = mapped_column (String(100) , nullable= False)
    phone : Mapped[str | None] = mapped_column (String(100) , nullable= True)
    email : Mapped[str | None] = mapped_column (String(100) , nullable = True)

    products: Mapped[list["Product"]] = relationship(back_populates="supplier")



# id	int	Integer	Primary Key
# name	str	String	NOT NULL
# phone	str	String	Nullable
# email	str	String	Nullable

