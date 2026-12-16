
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from backend.app.services import product as product_service


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# 1. Create Product
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    try:
        return product_service.create_product(db, product_data)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        ) from e


# 2. Get All Products
@router.get(
    "/",
    response_model=list[ProductResponse],
    status_code=status.HTTP_200_OK
)
def get_all_products(db: Session = Depends(get_db)):
    return product_service.get_all_products(db)


# 3. Get Product By ID
@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK
)
def get_product_by_id(
    product_id: int,
    db: Session = Depends(get_db)
):
    try:
        return product_service.get_product_by_id(db, product_id)

    except LookupError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        ) from e


# 4. Update Product
@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK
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

    except LookupError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        ) from e

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        ) from e


# 5. Delete Product
@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    try:
        product_service.delete_product(db, product_id)

    except LookupError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        ) from e

    return None
