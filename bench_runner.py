import time
from typing import Callable, TypeVar

from perf_store import FastQueryStore

T = TypeVar("T")


def timed(fn: Callable[[], T]) -> tuple[T, float]:
    start = time.perf_counter()
    result = fn()
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return result, elapsed_ms


def put_batch(store: FastQueryStore, items: list[tuple[str, str]]) -> int:
    if not items:
        return 0
    now = time.time()
    rows = [(k, v, now) for k, v in items]
    with store._conn:
        store._conn.executemany(
            """
            INSERT INTO kv_cache (k, v, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(k) DO UPDATE SET v = excluded.v, updated_at = excluded.updated_at
            """,
            rows,
        )
    for k, v in items:
        store._cache.set(k, v)
    return len(items)


def benchmark_store_reads(count: int = 200) -> dict[str, float]:
    store = FastQueryStore(":memory:", ttl_s=60.0)
    try:
        batch = [(f"k:{i}", f"v:{i}") for i in range(count)]
        _, write_ms = timed(lambda: put_batch(store, batch))
        _, hit_ms = timed(
            lambda: [store.get(f"k:{i}") for i in range(count)]
        )
        return {
            "count": float(count),
            "write_ms": round(write_ms, 3),
            "read_cached_ms": round(hit_ms, 3),
        }
    finally:
        store.close()
