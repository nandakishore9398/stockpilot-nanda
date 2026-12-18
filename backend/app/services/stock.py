
from sqlalchemy.orm import Session

from backend.app.crud import stock as stock_crud


def _update_stock(
    db: Session,
    product_id: int,
    quantity: int,
    reason: str,
    current_user_id: int,
    is_stock_in: bool,
):
    try:
        # 1. Retrieve and lock the product.
        product = stock_crud.get_product_for_update(
            db,
            product_id,
        )

        if product is None:
            raise LookupError("Product not found")

        # 2. Calculate the stock change.
        if is_stock_in:
            quantity_change = quantity
        else:
            quantity_change = -quantity

        # 3. Prevent negative inventory.
        if product.quantity + quantity_change < 0:
            raise ValueError(
                "Insufficient stock. Available quantity: "
                f"{product.quantity}"
            )

        # 4. Update product quantity.
        product.quantity += quantity_change

        # 5. Create movement record.
        movement = stock_crud.create_stock_movement(
            db,
            {
                "product_id": product.id,
                "quantity_change": quantity_change,
                "reason": reason,
                "created_by": current_user_id,
            },
        )

        # 6. Commit both operations together.
        db.commit()

        db.refresh(movement)

        return movement

    except Exception:
        db.rollback()
        raise


def stock_in(
    db: Session,
    product_id: int,
    quantity: int,
    reason: str,
    current_user_id: int,
):
    return _update_stock(
        db=db,
        product_id=product_id,
        quantity=quantity,
        reason=reason,
        current_user_id=current_user_id,
        is_stock_in=True,
    )


def stock_out(
    db: Session,
    product_id: int,
    quantity: int,
    reason: str,
    current_user_id: int,
):
    return _update_stock(
        db=db,
        product_id=product_id,
        quantity=quantity,
        reason=reason,
        current_user_id=current_user_id,
        is_stock_in=False,
    )
