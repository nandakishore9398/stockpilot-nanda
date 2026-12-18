
from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.schemas.order import OrderCreate, OrderUpdate
from backend.app.crud import order as order_crud


# Helper: Check order ownership
def check_order_access(order: Order, current_user):

    if current_user.role == "admin":
        return

    if order.created_by != current_user.id:
        raise PermissionError(
            "You do not have permission to access this order"
        )


# Helper: Prepare order items and calculate total
def prepare_order_items(db: Session, items):

    order_items = []
    total = Decimal("0.00")

    for item in items:

        product = order_crud.get_product_by_id(
            db,
            item.product_id
        )

        if product is None:
            raise LookupError(
                f"Product with ID {item.product_id} not found"
            )

        price = product.unit_price

        order_item = OrderItem(
            product_id=product.id,
            quantity=item.quantity,
            price=price
        )

        order_items.append(order_item)

        total += price * item.quantity

    return order_items, total


# 1. Create order
def create_order(
    db: Session,
    order_data: OrderCreate,
    current_user
):

    try:

        order_items, total = prepare_order_items(
            db,
            order_data.items
        )

        new_order = Order(
            customer_name=order_data.customer_name,
            created_by=current_user.id,
            total=total
        )

        new_order.items = order_items

        order_crud.create_order(db, new_order)

        db.commit()

        return order_crud.get_order_by_id(
            db,
            new_order.id
        )

    except Exception:
        db.rollback()
        raise


# 2. Get all orders
def get_all_orders(db: Session, current_user):

    if current_user.role == "admin":
        return order_crud.get_all_orders(db)

    return order_crud.get_all_orders(
        db,
        user_id=current_user.id
    )


# 3. Get order by ID
def get_order_by_id(
    db: Session,
    order_id: int,
    current_user
):

    order = order_crud.get_order_by_id(db, order_id)

    if order is None:
        raise LookupError("Order not found")

    check_order_access(order, current_user)

    return order


# 4. Update order
def update_order(
    db: Session,
    order_id: int,
    update_data: OrderUpdate,
    current_user
):

    order = get_order_by_id(
        db,
        order_id,
        current_user
    )

    try:

        if update_data.customer_name is not None:
            order.customer_name = update_data.customer_name

        if update_data.items is not None:

            order_items, total = prepare_order_items(
                db,
                update_data.items
            )

            order_crud.delete_order_items(db, order.id)

            db.flush()

            db.expire(order, ["items"])

            order.items = order_items
            order.total = total

        db.commit()

        return order_crud.get_order_by_id(
            db,
            order.id
        )

    except Exception:
        db.rollback()
        raise


# 5. Delete order
def delete_order(
    db: Session,
    order_id: int,
    current_user
):

    order = get_order_by_id(
        db,
        order_id,
        current_user
    )

    try:

        # Delete associated items first
        order_crud.delete_order_items(db, order.id)

        # Delete the order
        order_crud.delete_order(db, order)

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
