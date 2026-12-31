
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.models.stock_movement import StockMovement


def get_product_for_update(db: Session, product_id: int):
    """
    Retrieve and lock a product row until the transaction completes.
    """
    statement = (
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
    )

    return db.scalar(statement)


def create_stock_movement(
    db: Session,
    movement_data: dict,
):
    """
    Add a stock movement to the current transaction.
    Commit is handled by the service layer.
    """
    movement = StockMovement(**movement_data)
    db.add(movement)

    return movement


def get_stock_movements(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    product_id: int | None = None,
    supplier_id: int | None = None,
):
    statement = select(StockMovement)

    if product_id is not None:
        statement = statement.where(
            StockMovement.product_id == product_id
        )

    if supplier_id is not None:
        statement = statement.where(
            StockMovement.supplier_id == supplier_id
        )

    statement = (
        statement
        .order_by(
            StockMovement.created_at.desc(),
            StockMovement.id.desc(),
        )
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_stock_movement_by_id(
    db: Session,
    movement_id: int,
):
    statement = select(StockMovement).where(
        StockMovement.id == movement_id
    )

    return db.scalar(statement)


def decrease_stock_atomic(
    db: Session,
    product_id: int,
    quantity: int,
) -> bool:
    """
    Atomically decrease stock when sufficient quantity exists.
    Does not commit.
    """
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    statement = (
        update(Product)
        .where(
            Product.id == product_id,
            Product.quantity >= quantity,
        )
        .values(
            quantity=Product.quantity - quantity
        )
        .execution_options(synchronize_session=False)
    )

    result = db.execute(statement)

    return result.rowcount == 1


def increase_stock_atomic(
    db: Session,
    product_id: int,
    quantity: int,
) -> bool:
    """
    Atomically restore stock.
    Does not commit.
    """
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    statement = (
        update(Product)
        .where(Product.id == product_id)
        .values(
            quantity=Product.quantity + quantity
        )
        .execution_options(synchronize_session=False)
    )

    result = db.execute(statement)

    return result.rowcount == 1


def product_exists(db: Session, product_id: int) -> bool:
    statement = select(Product.id).where(
        Product.id == product_id
    )

    return db.scalar(statement) is not None
