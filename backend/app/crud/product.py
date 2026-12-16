
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.product import Product


# 1. Create Product
def create_product(db: Session, product_data: dict):
    try:
        new_product = Product(**product_data)

        db.add(new_product)
        db.commit()
        db.refresh(new_product)

        return new_product

    except Exception:
        db.rollback()
        raise


# 2. Get All Products
def get_all_products(db: Session):
    statement = select(Product)

    return db.scalars(statement).all()


# 3. Get Product By ID
def get_product_by_id(db: Session, product_id: int):
    return db.get(Product, product_id)


# 4. Update Product
def update_product(db: Session, product: Product, update_data: dict):
    try:
        for key, value in update_data.items():
            setattr(product, key, value)

        db.commit()
        db.refresh(product)

        return product

    except Exception:
        db.rollback()
        raise


# 5. Delete Product
def delete_product(db: Session, product: Product):
    try:
        db.delete(product)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
