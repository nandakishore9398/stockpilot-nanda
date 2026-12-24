import pytest

from backend.app.models.product import Product
from backend.app.core.product_cache import (
    product_detail_cache,
    low_stock_report_cache,
    product_cache_key,
)
from backend.app.services import product as product_service


@pytest.fixture(autouse=True)
def clear_product_caches():
    product_detail_cache.clear()
    low_stock_report_cache.clear()
    yield
    product_detail_cache.clear()
    low_stock_report_cache.clear()


def create_test_product(db, quantity=10, reorder_level=5):
    product = Product(
        sku="CCH-1001",
        name="Cache Test Product",
        unit_price=100,
        quantity=quantity,
        reorder_level=reorder_level,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def prime_product_caches(db, product_id):
    product_service.get_product_by_id(db, product_id)
    product_service.get_low_stock_report(db)

    assert product_detail_cache.get(
        product_cache_key(product_id)
    ) is not None

    assert low_stock_report_cache.get(
        "low_stock_report:1:50"
    ) is not None


def test_stock_in_invalidates_product_and_low_stock_caches(
    client,
    db,
    staff_user,
    auth_headers,
):
    product = create_test_product(db, quantity=3)
    prime_product_caches(db, product.id)

    response = client.post(
        "/stock/in",
        headers=auth_headers(staff_user),
        json={
            "product_id": product.id,
            "quantity": 5,
            "reason": "Cache invalidation test",
        },
    )

    assert response.status_code == 201

    assert product_detail_cache.get(
        product_cache_key(product.id)
    ) is None

    assert low_stock_report_cache.get(
        "low_stock_report:1:50"
    ) is None

    db.refresh(product)

    refreshed_product = product_service.get_product_by_id(
        db,
        product.id,
    )

    assert refreshed_product.quantity == 8


def test_order_creation_invalidates_product_and_low_stock_caches(
    client,
    db,
    staff_user,
    auth_headers,
):
    product = create_test_product(db, quantity=10)
    prime_product_caches(db, product.id)

    response = client.post(
        "/orders/",
        headers=auth_headers(staff_user),
        json={
            "customer_name": "Cache Order Customer",
            "items": [
                {
                    "product_id": product.id,
                    "quantity": 2,
                }
            ],
        },
    )

    assert response.status_code == 201

    assert product_detail_cache.get(
        product_cache_key(product.id)
    ) is None

    assert low_stock_report_cache.get(
        "low_stock_report:1:50"
    ) is None

    db.refresh(product)
    
    refreshed_product = product_service.get_product_by_id(
        db,
        product.id,
    )

    assert refreshed_product.quantity == 8
