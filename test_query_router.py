from query_router import QueryRouter
from speed_up import RuntimeContext


def test_fetch_or_compute_and_invalidate(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "router.db"))
    ctx = RuntimeContext.from_env()
    try:
        router = QueryRouter(ctx)
        calls = 0

        def compute() -> str:
            nonlocal calls
            calls += 1
            return "42.5"

        v1, h1 = router.fetch_or_compute("nav:demo", compute)
        v2, h2 = router.fetch_or_compute("nav:demo", compute)
        assert (v1, h1) == ("42.5", False)
        assert (v2, h2) == ("42.5", True)
        assert calls == 1

        router.invalidate("nav:demo")
        ctx.store._cache.clear()
        v3, h3 = router.fetch_or_compute("nav:demo", compute)
        assert (v3, h3) == ("42.5", False)
        assert calls >= 1
        assert router.stats()["db_path"].endswith("router.db")
    finally:
        ctx.close()
