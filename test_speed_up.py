from speed_up import RuntimeContext, optimize_sqlite_conn, quick_perf_summary


def test_runtime_context_and_index(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "speed.db"))
    ctx = RuntimeContext.from_env()
    try:
        optimize_sqlite_conn(ctx.store._conn)
        ctx.store.put("portfolio:nav", "25000.0")
        val, hit = ctx.store.get("portfolio:nav")
        assert val == "25000.0"
        assert hit is True
    finally:
        ctx.close()


def test_quick_perf_summary():
    summary = quick_perf_summary(25)
    assert summary["count"] == 25.0
