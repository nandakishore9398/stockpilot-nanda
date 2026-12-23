import math
import time
from typing import Any, Callable


class TTLCache:

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._cache: dict[str, tuple[Any, float]] = {}
        self._clock = clock

        self.hits = 0
        self.misses = 0

    def set(self, key: str, value: Any, ttl: float) -> None:

        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)):
            raise TypeError("TTL must be a number")

        if not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("TTL must be a positive finite number")

        expiration_time = self._clock() + ttl

        self._cache[key] = (value, expiration_time)

    def get(self, key: str) -> Any:

        entry = self._cache.get(key)

        if entry is None:
            self.misses += 1
            return None

        value, expiration_time = entry

        if self._clock() >= expiration_time:
            del self._cache[key]
            self.misses += 1
            return None

        self.hits += 1
        return value

    def delete(self, key: str) -> bool:

        if key in self._cache:
            del self._cache[key]
            return True

        return False

    def clear(self) -> None:

        self._cache.clear()

    def __len__(self) -> int:
        return len(self._cache)