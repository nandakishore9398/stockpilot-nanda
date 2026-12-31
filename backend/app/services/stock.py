from sqlalchemy.orm import Session

from backend.app.crud import stock as stock_crud
from backend.app.models.supplier import Supplier
from backend.app.core.product_cache import (
    invalidate_product_and_low_stock_cache,
)

def _apply_stock_movement(
    db: Session,
    product_id: int,
    movement_type: str,
    quantity: int,
    reason: str,
    current_user_id: int,
    supplier_id: int | None = None,
    notes: str | None = None,
):
    """
    Apply a stock movement atomically.

    Product quantity update and movement creation
    are committed or rolled back together.
    """

    try:
     
        product = stock_crud.get_product_for_update(
            db,
            product_id,
        )

        if product is None:
            raise LookupError("Product not found")

        if supplier_id is not None:
            supplier = db.get(Supplier, supplier_id)

            if supplier is None:
                raise LookupError("Supplier not found")


        if movement_type == "IN":

            if quantity <= 0:
                raise ValueError(
                    "IN quantity must be greater than zero"
                )

            quantity_change = quantity

        elif movement_type == "OUT":

            if quantity <= 0:
                raise ValueError(
                    "OUT quantity must be greater than zero"
                )

            quantity_change = -quantity

            if product.quantity < quantity:
                raise ValueError(
                    "Insufficient stock. Available quantity: "
                    f"{product.quantity}"
                )

        elif movement_type == "ADJUSTMENT":

            if quantity < 0:
                raise ValueError(
                    "Adjustment quantity cannot be negative"
                )

           
            quantity_change = quantity - product.quantity

        else:
            raise ValueError("Invalid movement type")

        
        product.quantity += quantity_change

       
        movement = stock_crud.create_stock_movement(
            db,
            {
                "product_id": product.id,
                "supplier_id": supplier_id,
                "movement_type": movement_type,
                "quantity_change": quantity_change,
                "reason": reason,
                "notes": notes,
                "created_by": current_user_id,
            },
        )

        # Commit product quantity and stock movement together.
        db.commit()

        # Invalidate only after the database commit succeeds.
        invalidate_product_and_low_stock_cache(product_id)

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
    supplier_id: int | None = None,
    notes: str | None = None,
):
    return _apply_stock_movement(
        db=db,
        product_id=product_id,
        movement_type="IN",
        quantity=quantity,
        reason=reason,
        current_user_id=current_user_id,
        supplier_id=supplier_id,
        notes=notes,
    )


def stock_out(
    db: Session,
    product_id: int,
    quantity: int,
    reason: str,
    current_user_id: int,
    supplier_id: int | None = None,
    notes: str | None = None,
):
    return _apply_stock_movement(
        db=db,
        product_id=product_id,
        movement_type="OUT",
        quantity=quantity,
        reason=reason,
        current_user_id=current_user_id,
        supplier_id=supplier_id,
        notes=notes,
    )



def create_stock_movement(
    db: Session,
    movement_data,
    current_user_id: int,
):
    return _apply_stock_movement(
        db=db,
        product_id=movement_data.product_id,
        movement_type=movement_data.movement_type,
        quantity=movement_data.quantity,
        reason=movement_data.reason,
        current_user_id=current_user_id,
        supplier_id=movement_data.supplier_id,
        notes=movement_data.notes,
    )




def list_stock_movements(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    product_id: int | None = None,
    supplier_id: int | None = None,
    search: str | None = None,
    movement_type: str | None = None,
    date_from=None,
    date_to=None,
):
    return stock_crud.get_stock_movements(
        db=db,
        skip=skip,
        limit=limit,
        product_id=product_id,
        supplier_id=supplier_id,
        search=search,
        movement_type=movement_type,
        date_from=date_from,
        date_to=date_to,
    )




def get_stock_movement(
    db: Session,
    movement_id: int,
):
    movement = stock_crud.get_stock_movement_by_id(
        db,
        movement_id,
    )

    if movement is None:
        raise LookupError("Stock movement not found")

    return movement