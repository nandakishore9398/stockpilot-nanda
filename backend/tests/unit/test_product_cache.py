from decimal import Decimal
from types import SimpleNamespace
from backend.app.core.cache import TTLCache

import pytest

from backend.app.core.product_cache import (
    product_detail_cache,
    low_stock_report_cache,
    product_cache_key,
    invalidate_product_and_low_stock_cache,
)

from backend.app.schemas.product import ProductResponse
from backend.app.services import product as product_service
from backend.app.crud import product as product_crud

from backend.app.core.cache import TTLCache


def test_product_detail_cache_expires_after_300_seconds(
    monkeypatch,
    sample_product,
):
    class FakeClock:
        current_time = 100.0

        def __call__(self):
            return self.current_time

    clock = FakeClock()
    timed_cache = TTLCache(clock=clock)

    monkeypatch.setattr(
        product_service,
        "product_detail_cache",
        timed_cache,
    )

    calls = {"count": 0}

    def fake_get_product(db, product_id):
        calls["count"] += 1
        return sample_product

    monkeypatch.setattr(
        product_crud,
        "get_product_by_id",
        fake_get_product,
    )

    product_service.get_product_by_id(None, 101)

    clock.current_time += 299
    product_service.get_product_by_id(None, 101)

    assert calls["count"] == 1

    clock.current_time += 2
    product_service.get_product_by_id(None, 101)

    assert calls["count"] == 2


def test_low_stock_cache_expires_after_60_seconds(
    monkeypatch,
    sample_product,
):
    class FakeClock:
        current_time = 100.0

        def __call__(self):
            return self.current_time

    clock = FakeClock()
    timed_cache = TTLCache(clock=clock)

    monkeypatch.setattr(
        product_service,
        "low_stock_report_cache",
        timed_cache,
    )

    calls = {"count": 0}

    def fake_get_all_products(**kwargs):
        calls["count"] += 1
        return [sample_product], 1

    monkeypatch.setattr(
        product_crud,
        "get_all_products",
        fake_get_all_products,
    )

    product_service.get_low_stock_report(None)

    clock.current_time += 59
    product_service.get_low_stock_report(None)

    assert calls["count"] == 1

    clock.current_time += 2
    product_service.get_low_stock_report(None)

    assert calls["count"] == 2


@pytest.fixture(autouse=True)
def clear_caches():
    product_detail_cache.clear()
    low_stock_report_cache.clear()
    yield
    product_detail_cache.clear()
    low_stock_report_cache.clear()


@pytest.fixture
def sample_product():
    return SimpleNamespace(
        id=101,
        sku="LAP-1001",
        name="Laptop",
        unit_price=Decimal("75000.00"),
        quantity=20,
        reorder_level=5,
        supplier_id=None,
    )


def test_product_detail_first_request_queries_database(
    monkeypatch,
    sample_product,
):
    calls = {"count": 0}

    def fake_get_product(db, product_id):
        calls["count"] += 1
        return sample_product

    monkeypatch.setattr(
        product_crud,
        "get_product_by_id",
        fake_get_product,
    )

    result = product_service.get_product_by_id(
        db=None,
        product_id=101,
    )

    assert result.id == 101
    assert calls["count"] == 1


def test_product_detail_second_request_uses_cache(
    monkeypatch,
    sample_product,
):
    calls = {"count": 0}

    def fake_get_product(db, product_id):
        calls["count"] += 1
        return sample_product

    monkeypatch.setattr(
        product_crud,
        "get_product_by_id",
        fake_get_product,
    )

    first = product_service.get_product_by_id(None, 101)
    second = product_service.get_product_by_id(None, 101)

    assert first.id == second.id
    assert calls["count"] == 1


def test_product_detail_missing_product_returns_404_error(
    monkeypatch,
):
    monkeypatch.setattr(
        product_crud,
        "get_product_by_id",
        lambda db, product_id: None,
    )

    with pytest.raises(LookupError, match="Product not found"):
        product_service.get_product_by_id(None, 999)


def test_product_cache_invalidation():
    product_detail_cache.set(
        product_cache_key(101),
        "cached product",
        ttl=300,
    )

    low_stock_report_cache.set(
        "low_stock_report:1:50",
        "cached report",
        ttl=60,
    )

    invalidate_product_and_low_stock_cache(101)

    assert product_detail_cache.get(
        product_cache_key(101)
    ) is None

    assert low_stock_report_cache.get(
        "low_stock_report:1:50"
    ) is None


def test_low_stock_report_uses_cache(
    monkeypatch,
    sample_product,
):
    calls = {"count": 0}

    def fake_get_all_products(**kwargs):
        calls["count"] += 1
        assert kwargs["low_stock"] is True
        return [sample_product], 1

    monkeypatch.setattr(
        product_crud,
        "get_all_products",
        fake_get_all_products,
    )

    first = product_service.get_low_stock_report(None)
    second = product_service.get_low_stock_report(None)

    assert first.total == 1
    assert second.total == 1
    assert calls["count"] == 1


def test_low_stock_cache_uses_separate_page_keys(
    monkeypatch,
    sample_product,
):
    calls = {"count": 0}

    def fake_get_all_products(**kwargs):
        calls["count"] += 1
        return [sample_product], 1

    monkeypatch.setattr(
        product_crud,
        "get_all_products",
        fake_get_all_products,
    )

    product_service.get_low_stock_report(None, page=1, size=50)
    product_service.get_low_stock_report(None, page=2, size=50)

    assert calls["count"] == 2


def test_etag_is_deterministic(sample_product):
    product = ProductResponse.model_validate(sample_product)

    first = product_service.generate_product_etag(product)
    second = product_service.generate_product_etag(product)

    assert first == second
    assert first.startswith('"')
    assert first.endswith('"')


def test_etag_changes_when_product_quantity_changes(sample_product):
    first_product = ProductResponse.model_validate(sample_product)

    changed_product = SimpleNamespace(
        id=101,
        sku="LAP-1001",
        name="Laptop",
        unit_price=Decimal("75000.00"),
        quantity=19,
        reorder_level=5,
        supplier_id=None,
    )

    second_product = ProductResponse.model_validate(changed_product)

    first_etag = product_service.generate_product_etag(first_product)
    second_etag = product_service.generate_product_etag(second_product)

    assert first_etag != second_etag


def test_etag_matches_exact_value():
    etag = '"abc123"'

    assert product_service.etag_matches(etag, etag)


def test_etag_matches_weak_validator():
    etag = '"abc123"'

    assert product_service.etag_matches(
        'W/"abc123"',
        etag,
    )


def test_etag_matches_one_of_multiple_values():
    etag = '"abc123"'

    assert product_service.etag_matches(
        '"other", "abc123"',
        etag,
    )


def test_etag_wildcard_matches():
    assert product_service.etag_matches(
        "*",
        '"abc123"',
    )


def test_etag_does_not_match_different_value():
    assert not product_service.etag_matches(
        '"different"',
        '"abc123"',
    )


def test_etag_does_not_match_missing_header():
    assert not product_service.etag_matches(
        None,
        '"abc123"',
    )