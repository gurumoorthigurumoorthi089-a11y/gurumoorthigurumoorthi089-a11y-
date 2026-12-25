import json
import time
import pytest

from fast_cache import TTLCache, benchmark_callable, make_payload_key


def test_lru_eviction_and_hit_rate():
    cache: TTLCache[str, int] = TTLCache(max_size=2)
    cache.set("a", 1)
    cache.set("b", 2)
    assert cache.get("a") == 1  # marks "a" most recent
    cache.set("c", 3)  # evicts "b"

    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    assert cache.stats.evictions == 1
    assert cache.stats.hit_rate_pct > 50.0

    summary = json.loads(cache.to_json())
    assert summary["size"] == 2


def test_ttl_expiration_and_get_or_compute():
    cache: TTLCache[str, str] = TTLCache(max_size=10, default_ttl_s=0.05)
    calls = {"count": 0}

    def slow_compute() -> str:
        calls["count"] += 1
        return "ready"

    assert cache.get_or_compute("job", slow_compute) == "ready"
    assert cache.get_or_compute("job", slow_compute) == "ready"
    assert calls["count"] == 1

    time.sleep(0.07)
    assert cache.get("job") is None
    assert cache.stats.expirations == 1


def test_payload_key_and_benchmark():
    k1 = make_payload_key("portfolio", {"b": 2, "a": 1})
    k2 = make_payload_key("portfolio", {"a": 1, "b": 2})
    assert k1 == k2

    bench = benchmark_callable(lambda: sum(range(100)), iterations=20, warmup=2)
    assert bench["iterations"] == 20.0
    assert bench["max_ms"] >= bench["min_ms"]


def test_invalid_cache_config():
    with pytest.raises(ValueError):
        TTLCache(max_size=0)
    with pytest.raises(ValueError):
        TTLCache(max_size=5, default_ttl_s=-1)
