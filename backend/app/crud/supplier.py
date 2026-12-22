
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.supplier import Supplier


def create_supplier(db: Session, supplier_data: dict):
    supplier = Supplier(**supplier_data)

    try:
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        return supplier
    except Exception:
        db.rollback()
        raise


def get_all_suppliers(db: Session):
    return db.scalars(select(Supplier)).all()


def get_supplier_by_id(db: Session, supplier_id: int):
    return db.get(Supplier, supplier_id)


def update_supplier(db: Session, supplier: Supplier, update_data: dict):
    try:
        for key, value in update_data.items():
            setattr(supplier, key, value)

        db.commit()
        db.refresh(supplier)
        return supplier
    except Exception:
        db.rollback()
        raise


def delete_supplier(db: Session, supplier: Supplier):
    try:
        db.delete(supplier)
        db.commit()
    except Exception:
        db.rollback()
        raise
