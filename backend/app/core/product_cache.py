from backend.app.core.cache import TTLCache


# Separate shared caches
product_detail_cache = TTLCache()
low_stock_report_cache = TTLCache()


# Cache expiration times
PRODUCT_DETAIL_TTL = 300
LOW_STOCK_REPORT_TTL = 60


def product_cache_key(product_id: int) -> str:
    return f"product:{product_id}"


def invalidate_product_cache(product_id: int) -> None:
    product_detail_cache.delete(
        product_cache_key(product_id)
    )


def invalidate_low_stock_cache() -> None:
    low_stock_report_cache.clear()


def invalidate_product_and_low_stock_cache(
    product_id: int,
) -> None:
    invalidate_product_cache(product_id)
    invalidate_low_stock_cache()