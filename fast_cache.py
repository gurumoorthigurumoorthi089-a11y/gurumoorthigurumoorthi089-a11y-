from __future__ import annotations

import hashlib
import json
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any, Callable, Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


@dataclass
class CacheStats:
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    expirations: int = 0

    @property
    def total_requests(self) -> int:
        return self.hits + self.misses

    @property
    def hit_rate_pct(self) -> float:
        total = self.total_requests
        if total == 0:
            return 0.0
        return (self.hits / total) * 100.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "expirations": self.expirations,
            "total_requests": self.total_requests,
            "hit_rate_pct": round(self.hit_rate_pct, 2),
        }


@dataclass
class _Entry(Generic[V]):
    value: V
    expires_at: float | None


class TTLCache(Generic[K, V]):
    """Bounded LRU cache with optional per-entry TTL using monotonic time."""

    def __init__(self, max_size: int = 1024, default_ttl_s: float | None = None) -> None:
        if isinstance(max_size, bool) or not isinstance(max_size, int) or max_size <= 0:
            raise ValueError("max_size must be a positive integer")
        if default_ttl_s is not None and (
            isinstance(default_ttl_s, bool)
            or not isinstance(default_ttl_s, (int, float))
            or default_ttl_s <= 0
        ):
            raise ValueError("default_ttl_s must be a positive number or None")
        self.max_size = max_size
        self.default_ttl_s = float(default_ttl_s) if default_ttl_s is not None else None
        self._store: OrderedDict[K, _Entry[V]] = OrderedDict()
        self.stats = CacheStats()

    def _is_expired(self, entry: _Entry[V], now: float) -> bool:
        return entry.expires_at is not None and now >= entry.expires_at

    def get(self, key: K, default: V | None = None) -> V | None:
        now = time.monotonic()
        entry = self._store.get(key)
        if entry is None:
            self.stats.misses += 1
            return default
        if self._is_expired(entry, now):
            del self._store[key]
            self.stats.expirations += 1
            self.stats.misses += 1
            return default
        self._store.move_to_end(key, last=True)
        self.stats.hits += 1
        return entry.value

    def set(self, key: K, value: V, ttl_s: float | None = None) -> None:
        now = time.monotonic()
        effective_ttl = self.default_ttl_s if ttl_s is None else float(ttl_s)
        expires_at = now + effective_ttl if effective_ttl is not None else None

        if key in self._store:
            self._store[key] = _Entry(value=value, expires_at=expires_at)
            self._store.move_to_end(key, last=True)
            return

        while len(self._store) >= self.max_size:
            self._store.popitem(last=False)
            self.stats.evictions += 1

        self._store[key] = _Entry(value=value, expires_at=expires_at)

    def get_or_compute(
        self,
        key: K,
        compute_fn: Callable[[], V],
        ttl_s: float | None = None,
    ) -> V:
        now = time.monotonic()
        entry = self._store.get(key)
        if entry is not None and not self._is_expired(entry, now):
            self._store.move_to_end(key, last=True)
            self.stats.hits += 1
            return entry.value
        if entry is not None:
            del self._store[key]
            self.stats.expirations += 1

        self.stats.misses += 1
        computed = compute_fn()
        self.set(key, computed, ttl_s=ttl_s)
        return computed

    def purge_expired(self) -> int:
        now = time.monotonic()
        expired_keys = [k for k, entry in self._store.items() if self._is_expired(entry, now)]
        for k in expired_keys:
            del self._store[k]
        self.stats.expirations += len(expired_keys)
        return len(expired_keys)

    def clear(self) -> None:
        self._store.clear()

    def __len__(self) -> int:
        return len(self._store)

    def to_json(self) -> str:
        return json.dumps(
            {"size": len(self._store), "max_size": self.max_size, "stats": self.stats.to_dict()},
            indent=2,
        )


def make_payload_key(namespace: str, payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    digest = hashlib.blake2b(canonical.encode("utf-8"), digest_size=16).hexdigest()
    return f"{namespace}:{digest}"


def benchmark_callable(
    fn: Callable[[], Any],
    iterations: int = 100,
    warmup: int = 5,
) -> dict[str, float]:
    if iterations <= 0 or warmup < 0:
        raise ValueError("iterations must be > 0 and warmup >= 0")
    for _ in range(warmup):
        fn()
    durations_ms: list[float] = []
    for _ in range(iterations):
        start = time.perf_counter()
        fn()
        durations_ms.append((time.perf_counter() - start) * 1000.0)
    durations_ms.sort()
    p95_idx = min(len(durations_ms) - 1, int(0.95 * (len(durations_ms) - 1)))
    return {
        "iterations": float(iterations),
        "total_ms": round(sum(durations_ms), 4),
        "avg_ms": round(sum(durations_ms) / len(durations_ms), 4),
        "min_ms": round(durations_ms[0], 4),
        "p95_ms": round(durations_ms[p95_idx], 4),
        "max_ms": round(durations_ms[-1], 4),
    }
