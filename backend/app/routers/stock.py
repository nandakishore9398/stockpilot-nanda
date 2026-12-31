
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.orm import Session
from datetime import date
from backend.app.core.dependencies import require_roles
from backend.app.db.dependencies import get_db

from backend.app.schemas.stock import (
    StockMovementRequest,
    StockMovementCreate,
    StockMovementResponse,
)

from backend.app.services import stock as stock_service


router = APIRouter(
    tags=["Stock"],
)


# ==================================================
# STOCK IN
# ==================================================

@router.post(
    "/stock/in",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def stock_in(
    data: StockMovementRequest,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff")),
):
    try:
        return stock_service.stock_in(
            db=db,
            product_id=data.product_id,
            quantity=data.quantity,
            reason=data.reason,
            current_user_id=current_user.id,
            supplier_id=data.supplier_id,
            notes=data.notes,
        )

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


# ==================================================
# STOCK OUT
# ==================================================

@router.post(
    "/stock/out",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def stock_out(
    data: StockMovementRequest,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff")),
):
    try:
        return stock_service.stock_out(
            db=db,
            product_id=data.product_id,
            quantity=data.quantity,
            reason=data.reason,
            current_user_id=current_user.id,
            supplier_id=data.supplier_id,
            notes=data.notes,
        )

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


# ==================================================
# CREATE STOCK MOVEMENT
# Supports IN, OUT and ADJUSTMENT
# ==================================================

@router.post(
    "/stock-movements",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_stock_movement(
    data: StockMovementCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin")),
):
    try:
        return stock_service.create_stock_movement(
            db=db,
            movement_data=data,
            current_user_id=current_user.id,
        )

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


# ==================================================
# LIST STOCK MOVEMENTS
# Supports pagination and optional filters
# ==================================================


@router.get(
    "/stock-movements",
    response_model=list[StockMovementResponse],
    status_code=status.HTTP_200_OK,
)
def list_stock_movements(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=100),
    movement_type: str | None = Query(
        None,
        pattern="^(IN|OUT|ADJUSTMENT)$",
    ),
    product_id: int | None = Query(None, gt=0),
    supplier_id: int | None = Query(None, gt=0),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff")),
):
    if date_from and date_to and date_from > date_to:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="date_from cannot be later than date_to",
        )

    return stock_service.list_stock_movements(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        movement_type=movement_type,
        product_id=product_id,
        supplier_id=supplier_id,
        date_from=date_from,
        date_to=date_to,
    )



# ==================================================
# GET STOCK MOVEMENT BY ID
# ==================================================

@router.get(
    "/stock-movements/{movement_id}",
    response_model=StockMovementResponse,
    status_code=status.HTTP_200_OK,
)
def get_stock_movement(
    movement_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "staff")),
):
    try:
        return stock_service.get_stock_movement(
            db=db,
            movement_id=movement_id,
        )

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
