
from sqlalchemy import select, delete
from sqlalchemy.orm import Session, selectinload

from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.product import Product


# 1. Create order
def create_order(db: Session, order: Order):
    db.add(order)
    db.flush()

    return order


# 2. Get all orders
def get_all_orders(db: Session, user_id: int | None = None):

    statement = select(Order).options(
        selectinload(Order.items)
    )

    # Staff receives only their own orders
    if user_id is not None:
        statement = statement.where(Order.created_by == user_id)

    statement = statement.order_by(Order.id.desc())

    return db.scalars(statement).all()


# 3. Get order by ID
def get_order_by_id(db: Session, order_id: int):

    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id)
    )

    return db.scalars(statement).first()


# 4. Get product by ID
def get_product_by_id(db: Session, product_id: int):

    return db.get(Product, product_id)


# 5. Delete order items
def delete_order_items(db: Session, order_id: int):

    statement = delete(OrderItem).where(
        OrderItem.order_id == order_id
    )

    db.execute(statement)


# 6. Delete order
def delete_order(db: Session, order: Order):

    db.delete(order)
    db.flush()
