
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.product import Product
from backend.app.crud import product as product_crud
from backend.app.schemas.product import ProductCreate, ProductUpdate


# Helper: Check whether the IntegrityError is caused by duplicate SKU
def is_duplicate_sku_error(error: IntegrityError) -> bool:

    original_error = error.orig

    diagnostics = getattr(original_error, "diag", None)

    constraint_name = getattr(diagnostics, "constraint_name", None)

    return constraint_name == "uq_products_sku"


# 1. Create Product
def create_product(db: Session, product_data: ProductCreate):

    # Check whether SKU already exists
    existing_product = (
        db.query(Product)
        .filter(Product.sku == product_data.sku)
        .first()
    )

    if existing_product:
        raise ValueError("Product with this SKU already exists")

    try:
        return product_crud.create_product(
            db,
            product_data.model_dump()
        )

    except IntegrityError as error:
        db.rollback()

        if is_duplicate_sku_error(error):
            raise ValueError(
                "Product with this SKU already exists"
            ) from error

        raise


# 2. Get All Products
def get_all_products(db: Session):

    return product_crud.get_all_products(db)


# 3. Get Product By ID
def get_product_by_id(db: Session, product_id: int):

    product = product_crud.get_product_by_id(db, product_id)

    if product is None:
        raise LookupError("Product not found")

    return product


# 4. Update Product
def update_product(
    db: Session,
    product_id: int,
    update_data: ProductUpdate
):

    product = get_product_by_id(db, product_id)

    # Check duplicate SKU
    # Exclude the current product from the duplicate check
    existing_product = (
        db.query(Product)
        .filter(
            Product.sku == update_data.sku,
            Product.id != product_id
        )
        .first()
    )

    if existing_product:
        raise ValueError("Another product already uses this SKU")

    try:
        return product_crud.update_product(
            db,
            product,
            update_data.model_dump()
        )

    except IntegrityError as error:
        db.rollback()

        if is_duplicate_sku_error(error):
            raise ValueError(
                "Another product already uses this SKU"
            ) from error

        raise


# 5. Delete Product
def delete_product(db: Session, product_id: int):

    product = get_product_by_id(db, product_id)

    # Business rule: Products associated with orders cannot be deleted
    if product.order_items:
        raise ValueError(
            "Cannot delete a product associated with existing orders"
        )

    return product_crud.delete_product(db, product)
