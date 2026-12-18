
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.models.stock_movement import StockMovement


def get_product_for_update(db: Session, product_id: int):
    """
    Retrieve and lock a product row until the current
    transaction completes.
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

    Commit is intentionally handled by the service layer.
    """

    movement = StockMovement(**movement_data)

    db.add(movement)

    return movement
