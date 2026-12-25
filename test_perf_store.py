from perf_store import FastQueryStore


def test_fast_query_store_hit_and_wal(tmp_path):
    store = FastQueryStore(tmp_path / "fast.db", ttl_s=60.0)
    try:
        store.put("nav:total", "10450.50")
        val1, hit1 = store.get("nav:total")
        assert val1 == "10450.50"
        assert hit1 is True

        store._cache.clear()
        val2, hit2 = store.get("nav:total")
        assert val2 == "10450.50"
        assert hit2 is False
    finally:
        store.close()
