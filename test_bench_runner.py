from bench_runner import benchmark_store_reads, put_batch, timed
from perf_store import FastQueryStore


def test_put_batch_and_timed():
    store = FastQueryStore(":memory:", ttl_s=60.0)
    try:
        written, ms = timed(lambda: put_batch(store, [("a", "1"), ("b", "2")]))
        assert written == 2
        assert ms >= 0.0
        val, hit = store.get("a")
        assert val == "1"
        assert hit is True
    finally:
        store.close()


def test_benchmark_store_reads():
    res = benchmark_store_reads(50)
    assert res["count"] == 50.0
    assert res["write_ms"] >= 0.0
    assert res["read_cached_ms"] >= 0.0
