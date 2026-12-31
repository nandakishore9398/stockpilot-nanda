
from collections import defaultdict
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


def check_order_access(order: Order, current_user):
    if current_user.role == "admin":
        return

    if order.created_by != current_user.id:
        raise PermissionError(
            "You do not have permission to access this order"
        )


def prepare_order_items(db: Session, items):
    order_items = []
    total = Decimal("0.00")

    for item in items:
        product = order_crud.get_product_by_id(
            db,
            item.product_id,
        )

        if product is None:
            raise LookupError(
                f"Product with ID {item.product_id} not found"
            )

        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                price=product.unit_price,
            )
        )

        total += product.unit_price * item.quantity

    return order_items, total


def _record_order_movement(
    db: Session,
    product,
    quantity_change: int,
    order_id: int,
    current_user_id: int,
):
    if quantity_change == 0:
        return

    movement_type = "IN" if quantity_change > 0 else "OUT"

    stock_crud.create_stock_movement(
        db,
        {
            "product_id": product.id,
            "supplier_id": product.supplier_id,
            "movement_type": movement_type,
            "quantity_change": quantity_change,
            "reason": f"Order #{order_id} inventory reconciliation",
            "notes": None,
            "created_by": current_user_id,
        },
    )


def _reconcile_order_stock(
    db: Session,
    order_id: int,
    old_items,
    new_items,
    current_user_id: int,
):
    old_quantities = defaultdict(int)
    new_quantities = defaultdict(int)

    for item in old_items:
        old_quantities[item.product_id] += item.quantity

    for item in new_items:
        new_quantities[item.product_id] += item.quantity

    product_ids = sorted(
        set(old_quantities) | set(new_quantities)
    )

    products = {}

    # Lock product rows in consistent order.
    for product_id in product_ids:
        product = stock_crud.get_product_for_update(
            db,
            product_id,
        )

        if product is None:
            raise LookupError(
                f"Product with ID {product_id} not found"
            )

        products[product_id] = product

    for product_id in product_ids:
        difference = (
            new_quantities[product_id]
            - old_quantities[product_id]
        )

        if difference > 0:
            updated = stock_crud.decrease_stock_atomic(
                db,
                product_id,
                difference,
            )

            if not updated:
                raise InsufficientStockError(
                    f"Insufficient stock for product ID {product_id}"
                )

        elif difference < 0:
            updated = stock_crud.increase_stock_atomic(
                db,
                product_id,
                abs(difference),
            )

            if not updated:
                raise LookupError(
                    f"Product with ID {product_id} not found"
                )

        if difference != 0:
            _record_order_movement(
                db=db,
                product=products[product_id],
                quantity_change=-difference,
                order_id=order_id,
                current_user_id=current_user_id,
            )

    return product_ids


# 1. Create order
def create_order(
    db: Session,
    order_data: OrderCreate,
    current_user,
):
    try:
        products = {}
        quantities = defaultdict(int)
        total = Decimal("0.00")

        # Aggregate quantities by product ID.
        for item in order_data.items:
            quantities[item.product_id] += item.quantity

        order_item_rows = []

        for product_id, quantity in quantities.items():
            product = order_crud.get_product_by_id(
                db,
                product_id,
            )

            if product is None:
                raise LookupError(
                    f"Product with ID {product_id} not found"
                )

            products[product_id] = product

            order_item_rows.append(
                {
                    "product_id": product_id,
                    "quantity": quantity,
                    "price": product.unit_price,
                }
            )

            total += product.unit_price * quantity

        new_order = Order(
            customer_name=order_data.customer_name,
            created_by=current_user.id,
            total=total,
        )

        order_crud.create_order(db, new_order)

        # Lock products in consistent order before stock deduction.
        for product_id in sorted(products):
            locked_product = stock_crud.get_product_for_update(
                db,
                product_id,
            )

            if locked_product is None:
                raise LookupError(
                    f"Product with ID {product_id} not found"
                )

            products[product_id] = locked_product

        # Deduct aggregated quantities.
        for product_id in sorted(quantities):
            quantity = quantities[product_id]

            updated = stock_crud.decrease_stock_atomic(
                db,
                product_id,
                quantity,
            )

            if not updated:
                raise InsufficientStockError(
                    f"Insufficient stock for product ID {product_id}"
                )

        for row in order_item_rows:
            row["order_id"] = new_order.id

        db.execute(
            insert(OrderItem),
            order_item_rows,
        )

        for product_id, quantity in quantities.items():
            _record_order_movement(
                db=db,
                product=products[product_id],
                quantity_change=-quantity,
                order_id=new_order.id,
                current_user_id=current_user.id,
            )

        db.commit()

        for product_id in products:
            invalidate_product_and_low_stock_cache(product_id)

        return order_crud.get_order_by_id(
            db,
            new_order.id,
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
        user_id=current_user.id,
    )


# 3. Get order by ID
def get_order_by_id(
    db: Session,
    order_id: int,
    current_user,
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
    current_user,
):
    try:
        # Lock order row before reading its items.
        order = order_crud.get_order_for_update(
            db,
            order_id,
        )

        if order is None:
            raise LookupError("Order not found")

        check_order_access(order, current_user)

        affected_product_ids = set()

        if update_data.customer_name is not None:
            order.customer_name = update_data.customer_name

        if update_data.items is not None:
            old_items = list(order.items)

            new_items, total = prepare_order_items(
                db,
                update_data.items,
            )

            affected_product_ids = set(
                _reconcile_order_stock(
                    db=db,
                    order_id=order.id,
                    old_items=old_items,
                    new_items=new_items,
                    current_user_id=current_user.id,
                )
            )

            order_crud.delete_order_items(
                db,
                order.id,
            )

            db.flush()
            db.expire(order, ["items"])

            order.items = new_items
            order.total = total

        db.commit()

        for product_id in affected_product_ids:
            invalidate_product_and_low_stock_cache(product_id)

        return order_crud.get_order_by_id(
            db,
            order.id,
        )

    except Exception:
        db.rollback()
        raise


# 5. Delete order
def delete_order(
    db: Session,
    order_id: int,
    current_user,
):
    try:
        # Lock order row before reading its items.
        order = order_crud.get_order_for_update(
            db,
            order_id,
        )

        if order is None:
            raise LookupError("Order not found")

        check_order_access(order, current_user)

        old_items = list(order.items)

        affected_product_ids = _reconcile_order_stock(
            db=db,
            order_id=order.id,
            old_items=old_items,
            new_items=[],
            current_user_id=current_user.id,
        )

        order_crud.delete_order_items(
            db,
            order.id,
        )

        order_crud.delete_order(
            db,
            order,
        )

        db.commit()

        for product_id in affected_product_ids:
            invalidate_product_and_low_stock_cache(product_id)

        return True

    except Exception:
        db.rollback()
        raise
