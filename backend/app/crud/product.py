
from sqlalchemy import select, func, or_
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


# 2. Get All Products with Search, Filtering, Sorting and Pagination
def get_all_products(
    db: Session,
    search: str | None = None,
    supplier_id: int | None = None,
    low_stock: bool | None = None,
    sort_by: str | None = None,
    order: str = "asc",
    page: int = 1,
    size: int = 10,
):

    conditions = []

    # Search by product name OR SKU
    if search:
        search = search.strip()

        if search:
            search_pattern = f"%{search}%"

            conditions.append(
                or_(
                    Product.name.ilike(search_pattern),
                    Product.sku.ilike(search_pattern)
                )
            )

    # Supplier filter
    if supplier_id is not None:
        conditions.append(
            Product.supplier_id == supplier_id
        )

    # Low-stock filter
    if low_stock is True:
        conditions.append(
            Product.quantity <= Product.reorder_level
        )

    elif low_stock is False:
        conditions.append(
            Product.quantity > Product.reorder_level
        )

    # Count matching products BEFORE pagination
    count_statement = (
        select(func.count())
        .select_from(Product)
        .where(*conditions)
    )

    total = db.scalar(count_statement) or 0

    # Allowed sorting fields
    allowed_sort_fields = {
        "quantity": Product.quantity,
        "unit_price": Product.unit_price,
    }

    # Build product query
    statement = select(Product).where(*conditions)

    # Apply sorting
    if sort_by is not None:
        sort_column = allowed_sort_fields[sort_by]

        if order == "desc":
            statement = statement.order_by(
                sort_column.desc(),
                Product.id.asc()
            )
        else:
            statement = statement.order_by(
                sort_column.asc(),
                Product.id.asc()
            )

    else:
        statement = statement.order_by(Product.id.asc())

    # Calculate offset
    offset = (page - 1) * size

    # Apply database pagination
    statement = statement.offset(offset).limit(size)

    products = db.scalars(statement).all()

    return products, total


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
