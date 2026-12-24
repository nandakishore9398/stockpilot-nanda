
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user

from backend.app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse
)

from backend.app.services import order as order_service


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# Helper: Convert service exceptions into HTTP responses
def handle_order_exception(error):


    if isinstance(error, order_service.InsufficientStockError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    if isinstance(error, LookupError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    if isinstance(error, PermissionError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    if isinstance(error, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


# 1. Create order
@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return order_service.create_order(
            db,
            order_data,
            current_user
        )

    except (LookupError, PermissionError, ValueError) as error:
        handle_order_exception(error)


# 2. Get all orders
@router.get(
    "/",
    response_model=list[OrderResponse]
)
def get_all_orders(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return order_service.get_all_orders(
        db,
        current_user
    )


# 3. Get order by ID
@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return order_service.get_order_by_id(
            db,
            order_id,
            current_user
        )

    except (LookupError, PermissionError) as error:
        handle_order_exception(error)


# 4. Update order
@router.patch(
    "/{order_id}",
    response_model=OrderResponse
)
def update_order(
    order_id: int,
    update_data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return order_service.update_order(
            db,
            order_id,
            update_data,
            current_user
        )

    except (LookupError, PermissionError, ValueError) as error:
        handle_order_exception(error)


# 5. Delete order
@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        order_service.delete_order(
            db,
            order_id,
            current_user
        )

        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except (LookupError, PermissionError) as error:
        handle_order_exception(error)
