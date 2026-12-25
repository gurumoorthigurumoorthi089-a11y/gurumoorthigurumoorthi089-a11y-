from fin_app import FinancialApp


def test_financial_app_summary_and_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "app.db"))
    app = FinancialApp.create()
    try:
        r1 = app.summarize_series("returns", [10.0, 20.0, 30.0])
        r2 = app.summarize_series("returns", [10.0, 20.0, 30.0])
        assert r1["total"] == 60.0
        assert r1["cache_hit"] == 0.0
        assert r2["cache_hit"] == 1.0
        assert len(app.audit.filter_by_actor("fin_app")) == 2
    finally:
        app.close()
