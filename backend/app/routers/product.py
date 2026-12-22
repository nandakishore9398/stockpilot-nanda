from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
    Request,
    Response,
)

from sqlalchemy.orm import Session

from backend.app.core.dependencies import require_roles
from backend.app.db.dependencies import get_db

from backend.app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductPaginatedResponse,
)

from backend.app.services import product as product_service


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# 1. Create Product — Admin only
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))]
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    try:
        return product_service.create_product(db, product_data)

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error


# 2. Get All Products — Admin only
@router.get(
    "/",
    response_model=ProductPaginatedResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def get_all_products(
    search: str | None = Query(default=None),
    supplier_id: int | None = Query(default=None, gt=0),
    low_stock: bool | None = Query(default=None),
    sort_by: Literal["quantity", "unit_price"] | None = Query(
        default=None
    ),
    order: Literal["asc", "desc"] = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    return product_service.get_all_products(
        db=db,
        search=search,
        supplier_id=supplier_id,
        low_stock=low_stock,
        sort_by=sort_by,
        order=order,
        page=page,
        size=size,
    )


# Cache statistics — Admin only
@router.get(
    "/cache-stats",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def get_cache_stats():
    return product_service.get_cache_stats()
# 3. Low-stock report — Admin only
# Keep this BEFORE /{product_id}.
@router.get(
    "/low-stock",
    response_model=ProductPaginatedResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def get_low_stock_report(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=50, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return product_service.get_low_stock_report(
        db=db,
        page=page,
        size=size,
    )


# 4. Get Product By ID — Admin only, with ETag
@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def get_product_by_id(
    product_id: int,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    try:
        product = product_service.get_product_by_id(
            db,
            product_id
        )

        etag = product_service.generate_product_etag(product)

        response.headers["ETag"] = etag

        if product_service.etag_matches(
            request.headers.get("If-None-Match"),
            etag,
        ):
            return Response(
                status_code=status.HTTP_304_NOT_MODIFIED,
                headers={"ETag": etag},
            )

        return product

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error


# 5. Update Product — Admin only
@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def update_product(
    product_id: int,
    update_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    try:
        return product_service.update_product(
            db,
            product_id,
            update_data
        )

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error


# 6. Delete Product — Admin only
@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("admin"))]
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    try:
        product_service.delete_product(db, product_id)

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error

    return None