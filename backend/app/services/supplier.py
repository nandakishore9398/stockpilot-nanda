
from sqlalchemy.orm import Session

from backend.app.crud import supplier as supplier_crud


def create_supplier(db: Session, data):
    return supplier_crud.create_supplier(db, data.model_dump())


def get_all_suppliers(db: Session, search: str | None = None):
    return supplier_crud.get_all_suppliers(
        db,
        search=search,
    )


def get_supplier_by_id(db: Session, supplier_id: int):
    supplier = supplier_crud.get_supplier_by_id(db, supplier_id)

    if supplier is None:
        raise LookupError("Supplier not found")

    return supplier


def update_supplier(db: Session, supplier_id: int, data):
    supplier = get_supplier_by_id(db, supplier_id)

    update_data = data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    )

    if not update_data:
        raise ValueError("No update fields provided")

    return supplier_crud.update_supplier(
        db,
        supplier,
        update_data,
    )


def delete_supplier(db: Session, supplier_id: int):
    supplier = get_supplier_by_id(db, supplier_id)

    if supplier.products:
        raise ValueError(
            "Cannot delete a supplier linked to existing products"
        )

    supplier_crud.delete_supplier(db, supplier)
