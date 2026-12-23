
import json
import hashlib

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.product import Product
from backend.app.models.supplier import Supplier

from backend.app.crud import product as product_crud

from backend.app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductPaginatedResponse,
)

from backend.app.core.product_cache import (
    product_detail_cache,
    low_stock_report_cache,
    PRODUCT_DETAIL_TTL,
    LOW_STOCK_REPORT_TTL,
    product_cache_key,
    invalidate_product_cache,
    invalidate_low_stock_cache,
)


# Helper: Check whether IntegrityError is caused by duplicate SKU
def is_duplicate_sku_error(error: IntegrityError) -> bool:
    original_error = error.orig
    diagnostics = getattr(original_error, "diag", None)
    constraint_name = getattr(diagnostics, "constraint_name", None)

    return constraint_name == "uq_products_sku"


# Helper: Validate supplier
def validate_supplier(
    db: Session,
    supplier_id: int | None,
) -> None:
    if supplier_id is None:
        return

    supplier = db.get(Supplier, supplier_id)

    if supplier is None:
        raise LookupError("Supplier not found")


# 1. Create Product
def create_product(db: Session, product_data: ProductCreate):

    validate_supplier(db, product_data.supplier_id)

    existing_product = (
        db.query(Product)
        .filter(Product.sku == product_data.sku)
        .first()
    )

    if existing_product:
        raise ValueError("Product with this SKU already exists")

    try:
        created_product = product_crud.create_product(
            db,
            product_data.model_dump()
        )

        # Invalidate cache after successful database commit.
        invalidate_low_stock_cache()

        return created_product

    except IntegrityError as error:
        db.rollback()

        if is_duplicate_sku_error(error):
            raise ValueError(
                "Product with this SKU already exists"
            ) from error

        raise


# 2. Get All Products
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

    products, total = product_crud.get_all_products(
        db=db,
        search=search,
        supplier_id=supplier_id,
        low_stock=low_stock,
        sort_by=sort_by,
        order=order,
        page=page,
        size=size,
    )

    return {
        "items": products,
        "total": total,
        "page": page,
        "size": size,
    }


# 3. Get Product By ID - Read-through cache
def get_product_by_id(db: Session, product_id: int):

    cache_key = product_cache_key(product_id)

    # Check cache first.
    cached_product = product_detail_cache.get(cache_key)

    if cached_product is not None:
        return cached_product

    # Cache miss: fetch from database.
    product = product_crud.get_product_by_id(
        db,
        product_id
    )

    if product is None:
        raise LookupError("Product not found")

    # Store a Pydantic snapshot, not a live SQLAlchemy object.
    product_response = ProductResponse.model_validate(product)

    product_detail_cache.set(
        cache_key,
        product_response,
        ttl=PRODUCT_DETAIL_TTL,
    )

    return product_response


# 4. Low-stock report - Read-through cache
def get_low_stock_report(
    db: Session,
    page: int = 1,
    size: int = 50,
):

    cache_key = f"low_stock_report:{page}:{size}"

    cached_report = low_stock_report_cache.get(cache_key)

    if cached_report is not None:
        return cached_report

    products, total = product_crud.get_all_products(
        db=db,
        low_stock=True,
        page=page,
        size=size,
    )

    report = ProductPaginatedResponse(
        items=[
            ProductResponse.model_validate(product)
            for product in products
        ],
        total=total,
        page=page,
        size=size,
    )

    low_stock_report_cache.set(
        cache_key,
        report,
        ttl=LOW_STOCK_REPORT_TTL,
    )

    return report


# 5. Update Product
def update_product(
    db: Session,
    product_id: int,
    update_data: ProductUpdate,
):

    product = product_crud.get_product_by_id(db, product_id)

    if product is None:
        raise LookupError("Product not found")

    # Validate supplier only when supplied in the update.
    update_fields = update_data.model_dump(exclude_unset=True)

    if "supplier_id" in update_fields:
        validate_supplier(db, update_fields["supplier_id"])

    if "sku" in update_fields:
        existing_product = (
            db.query(Product)
            .filter(
                Product.sku == update_fields["sku"],
                Product.id != product_id
            )
            .first()
        )

        if existing_product:
            raise ValueError(
                "Another product already uses this SKU"
            )

    try:
        updated_product = product_crud.update_product(
            db,
            product,
            update_fields
        )

        # Invalidate only after successful commit.
        invalidate_product_cache(product_id)
        invalidate_low_stock_cache()

        return updated_product

    except IntegrityError as error:
        db.rollback()

        if is_duplicate_sku_error(error):
            raise ValueError(
                "Another product already uses this SKU"
            ) from error

        raise


# 6. Delete Product
def delete_product(db: Session, product_id: int):

    product = product_crud.get_product_by_id(db, product_id)

    if product is None:
        raise LookupError("Product not found")

    if product.order_items:
        raise ValueError(
            "Cannot delete a product associated with existing orders"
        )

    if product.stock_movements:
        raise ValueError(
            "Cannot delete a product with existing stock movements"
        )

    result = product_crud.delete_product(db, product)

    # Invalidate only after successful commit.
    invalidate_product_cache(product_id)
    invalidate_low_stock_cache()

    return result


# 7. Generate deterministic ETag
def generate_product_etag(product: ProductResponse) -> str:

    product_data = product.model_dump(mode="json")

    serialized_data = json.dumps(
        product_data,
        sort_keys=True,
        separators=(",", ":"),
    )

    digest = hashlib.sha256(
        serialized_data.encode("utf-8")
    ).hexdigest()

    return f'"{digest}"'


# 8. Check If-None-Match
def etag_matches(
    if_none_match: str | None,
    current_etag: str,
) -> bool:

    if not if_none_match:
        return False

    if if_none_match.strip() == "*":
        return True

    current_value = current_etag.removeprefix("W/")

    candidates = [
        tag.strip().removeprefix("W/")
        for tag in if_none_match.split(",")
    ]

    return current_value in candidates
def get_cache_stats():

    return {
        "product_detail": {
            "hits": product_detail_cache.hits,
            "misses": product_detail_cache.misses,
            "entries": len(product_detail_cache),
        },
        "low_stock_report": {
            "hits": low_stock_report_cache.hits,
            "misses": low_stock_report_cache.misses,
            "entries": len(low_stock_report_cache),
        },
    }