
from datetime import date, datetime, time, timedelta

from sqlalchemy import select, update, or_
from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.models.stock_movement import StockMovement
from backend.app.models.supplier import Supplier


def get_product_for_update(db: Session, product_id: int):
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
    movement = StockMovement(**movement_data)
    db.add(movement)

    return movement



def get_stock_movements(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    product_id: int | None = None,
    supplier_id: int | None = None,
    search: str | None = None,
    movement_type: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
):
    statement = (
        select(StockMovement)
        .join(Product, StockMovement.product_id == Product.id)
        .outerjoin(
            Supplier,
            StockMovement.supplier_id == Supplier.id,
        )
    )

    if product_id is not None:
        statement = statement.where(
            StockMovement.product_id == product_id
        )

    if supplier_id is not None:
        statement = statement.where(
            StockMovement.supplier_id == supplier_id
        )

    if movement_type is not None:
        statement = statement.where(
            StockMovement.movement_type == movement_type
        )

    if search and search.strip():
        search_term = f"%{search.strip()}%"

        statement = statement.where(
            or_(
                StockMovement.reason.ilike(search_term),
                StockMovement.notes.ilike(search_term),
                Product.name.ilike(search_term),
                Supplier.name.ilike(search_term),
            )
        )

    if date_from is not None:
        start_datetime = datetime.combine(
            date_from,
            time.min,
        )

        statement = statement.where(
            StockMovement.created_at >= start_datetime
        )

    if date_to is not None:
        end_datetime = datetime.combine(
            date_to + timedelta(days=1),
            time.min,
        )

        statement = statement.where(
            StockMovement.created_at < end_datetime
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
