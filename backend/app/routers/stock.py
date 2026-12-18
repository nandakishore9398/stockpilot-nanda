
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from backend.app.core.dependencies import (
    get_current_user,
    require_roles,
)
from backend.app.db.dependencies import get_db
from backend.app.schemas.stock import (
    StockMovementRequest,
    StockMovementResponse,
)
from backend.app.services import stock as stock_service


router = APIRouter(
    prefix="/stock",
    tags=["Stock"],
)


@router.post(
    "/in",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def stock_in(
    data: StockMovementRequest,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("admin", "staff")
    ),
):
    try:
        return stock_service.stock_in(
            db=db,
            product_id=data.product_id,
            quantity=data.quantity,
            reason=data.reason,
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


@router.post(
    "/out",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def stock_out(
    data: StockMovementRequest,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("admin", "staff")
    ),
):
    try:
        return stock_service.stock_out(
            db=db,
            product_id=data.product_id,
            quantity=data.quantity,
            reason=data.reason,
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
