
from decimal import Decimal

from sqlalchemy import insert
from sqlalchemy.orm import Session

from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.schemas.order import OrderCreate, OrderUpdate

from backend.app.crud import order as order_crud
from backend.app.crud import stock as stock_crud

from backend.app.core.product_cache import (
    invalidate_product_and_low_stock_cache,
)


class InsufficientStockError(ValueError):
    """Raised when a product does not have enough stock."""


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
        # Step 1: Fetch products and prepare order item data.
        products = {}
        total = Decimal("0.00")
        order_item_rows = []

        for item in order_data.items:

            product = order_crud.get_product_by_id(
                db,
                item.product_id
            )

            if product is None:
                raise LookupError(
                    f"Product with ID {item.product_id} not found"
                )

            products[product.id] = product

            price = product.unit_price

            order_item_rows.append({
                "product_id": product.id,
                "quantity": item.quantity,
                "price": price,
            })

            total += price * item.quantity

        # Step 2: Create order and obtain its ID.
        new_order = Order(
            customer_name=order_data.customer_name,
            created_by=current_user.id,
            total=total,
        )

        order_crud.create_order(db, new_order)

        # Step 3: Atomically decrease stock.
        # Consistent product ID ordering reduces deadlock risk.
        for product_id in sorted(products):

            item = next(
                item for item in order_data.items
                if item.product_id == product_id
            )

            updated = stock_crud.decrease_stock_atomic(
                db,
                product_id,
                item.quantity,
            )

            if not updated:

                if not stock_crud.product_exists(db, product_id):
                    raise LookupError(
                        f"Product with ID {product_id} not found"
                    )

                raise InsufficientStockError(
                    f"Insufficient stock for product ID {product_id}"
                )

        # Step 4: Bulk insert all order items.
        for row in order_item_rows:
            row["order_id"] = new_order.id

        db.execute(
            insert(OrderItem),
            order_item_rows,
        )

        # Step 5: Create OUT stock movements.
        for item in order_data.items:

            product = products[item.product_id]

            stock_crud.create_stock_movement(
                db,
                {
                    "product_id": product.id,
                    "supplier_id": product.supplier_id,
                    "movement_type": "OUT",
                    "quantity_change": -item.quantity,
                    "reason": f"Order #{new_order.id}",
                    "notes": None,
                    "created_by": current_user.id,
                }
            )

        # Step 6: Commit everything together.
        db.commit()

        # Step 7: Invalidate caches only after successful commit.
        for product_id in products:
            invalidate_product_and_low_stock_cache(product_id)

        # Step 8: Return order with its items.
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

        order_crud.delete_order_items(db, order.id)
        order_crud.delete_order(db, order)

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
