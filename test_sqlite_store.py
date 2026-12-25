import pytest

from sqlite_store import Record, SQLiteStore


def test_sqlite_crud_and_batch(tmp_path):
    store = SQLiteStore(tmp_path / "app.db")
    try:
        store.upsert("portfolio", "nav", {"value": 12500.0})
        assert store.get("portfolio", "nav") == {"value": 12500.0}

        store.upsert("portfolio", "nav", {"value": 13000.0})
        assert store.get("portfolio", "nav") == {"value": 13000.0}

        inserted = store.upsert_many(
            [
                Record("b", "metrics", {"v": 2}),
                Record("a", "metrics", {"v": 1}),
            ]
        )
        assert inserted == 2
        assert [r.key for r in store.list_namespace("metrics")] == ["a", "b"]
        assert store.count() == 3
        assert store.delete("metrics", "a") is True
        assert store.count("metrics") == 1
    finally:
        store.close()


def test_sqlite_validation():
    store = SQLiteStore()
    try:
        with pytest.raises(ValueError):
            store.upsert("", "k", {})
    finally:
        store.close()
