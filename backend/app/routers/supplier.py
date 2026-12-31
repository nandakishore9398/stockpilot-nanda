
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query, status
from backend.app.core.dependencies import require_roles
from backend.app.db.dependencies import get_db
from backend.app.schemas.supplier import (
    SupplierCreate,
    SupplierUpdate,
    SupplierResponse
)
from backend.app.services import supplier as supplier_service


router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)


@router.post(
    "/",
    response_model=SupplierResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))]
)
def create_supplier(data: SupplierCreate, db: Session = Depends(get_db)):
    return supplier_service.create_supplier(db, data)



@router.get(
    "/",
    response_model=list[SupplierResponse],
    dependencies=[Depends(require_roles("admin", "staff"))]
)
def get_suppliers(
    search: str | None = Query(None, max_length=100),
    db: Session = Depends(get_db),
):
    return supplier_service.get_all_suppliers(
        db,
        search=search,
    )


@router.get(
    "/{supplier_id}",
    response_model=SupplierResponse,
    dependencies=[Depends(require_roles("admin", "staff"))]
)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    try:
        return supplier_service.get_supplier_by_id(db, supplier_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.put(
    "/{supplier_id}",
    response_model=SupplierResponse,
    dependencies=[Depends(require_roles("admin"))]
)
def update_supplier(
    supplier_id: int,
    data: SupplierUpdate,
    db: Session = Depends(get_db)
):
    try:
        return supplier_service.update_supplier(db, supplier_id, data)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.delete(
    "/{supplier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("admin"))]
)
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    try:
        supplier_service.delete_supplier(db, supplier_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    return None
