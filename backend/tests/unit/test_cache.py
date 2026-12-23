
import pytest

from app.core.cache import TTLCache


@pytest.fixture
def cache():
    return TTLCache()


@pytest.fixture
def fake_clock():
    class FakeClock:
        def __init__(self):
            self.current_time = 100.0

        def __call__(self):
            return self.current_time

        def advance(self, seconds):
            self.current_time += seconds

    return FakeClock()


@pytest.fixture
def timed_cache(fake_clock):
    return TTLCache(clock=fake_clock)


def test_store_and_retrieve(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)

    assert timed_cache.get("product_101") == "Laptop"


def test_missing_key(cache):
    assert cache.get("missing") is None


def test_delete_key(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)

    result = timed_cache.delete("product_101")

    assert result is True
    assert timed_cache.get("product_101") is None


def test_delete_nonexistent_key(cache):
    assert cache.delete("missing") is False


def test_clear_cache(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)
    timed_cache.set("product_102", "Keyboard", ttl=60)

    timed_cache.clear()

    assert len(timed_cache) == 0
    assert timed_cache.get("product_101") is None
    assert timed_cache.get("product_102") is None


def test_expiration(timed_cache, fake_clock):
    timed_cache.set("product_101", "Laptop", ttl=10)

    fake_clock.advance(11)

    assert timed_cache.get("product_101") is None


def test_hit_counter(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)

    timed_cache.get("product_101")
    timed_cache.get("product_101")

    assert timed_cache.hits == 2


def test_miss_counter(timed_cache):
    timed_cache.get("missing_1")
    timed_cache.get("missing_2")

    assert timed_cache.misses == 2


def test_expired_entry_increments_miss(timed_cache, fake_clock):
    timed_cache.set("product_101", "Laptop", ttl=5)

    fake_clock.advance(6)

    assert timed_cache.get("product_101") is None
    assert timed_cache.misses == 1


def test_overwrite_key(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)
    timed_cache.set("product_101", "Desktop", ttl=60)

    assert timed_cache.get("product_101") == "Desktop"


def test_overwrite_resets_expiration(timed_cache, fake_clock):
    timed_cache.set("product_101", "Laptop", ttl=10)

    fake_clock.advance(8)

    timed_cache.set("product_101", "Desktop", ttl=20)

    fake_clock.advance(5)

    assert timed_cache.get("product_101") == "Desktop"

    fake_clock.advance(16)

    assert timed_cache.get("product_101") is None


@pytest.mark.parametrize("ttl", [0, -1, -100])
def test_invalid_nonpositive_ttl(timed_cache, ttl):
    with pytest.raises(ValueError):
        timed_cache.set("product_101", "Laptop", ttl=ttl)


@pytest.mark.parametrize("ttl", ["60", None, True])
def test_invalid_ttl_type(timed_cache, ttl):
    with pytest.raises(TypeError):
        timed_cache.set("product_101", "Laptop", ttl=ttl)


@pytest.mark.parametrize("ttl", [float("inf"), float("-inf"), float("nan")])
def test_invalid_nonfinite_ttl(timed_cache, ttl):
    with pytest.raises(ValueError):
        timed_cache.set("product_101", "Laptop", ttl=ttl)


def test_clear_preserves_statistics(timed_cache):
    timed_cache.set("product_101", "Laptop", ttl=60)

    timed_cache.get("product_101")
    timed_cache.get("missing")

    timed_cache.clear()

    assert timed_cache.hits == 1
    assert timed_cache.misses == 1
    assert len(timed_cache) == 0


def test_expiration_boundary(timed_cache, fake_clock):
    timed_cache.set("product_101", "Laptop", ttl=10)

    fake_clock.advance(10)

    assert timed_cache.get("product_101") is None


def test_independent_cache_instances():
    cache_one = TTLCache()
    cache_two = TTLCache()

    cache_one.set("product", "Laptop", ttl=60)

    assert cache_one.get("product") == "Laptop"
    assert cache_two.get("product") is None
