import sqlite3
import time
from pathlib import Path
from typing import Any

from fast_cache import TTLCache


class FastQueryStore:
    def __init__(self, db_path: str | Path = ":memory:", ttl_s: float = 30.0) -> None:
        self.db_path = str(db_path)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._cache: TTLCache[str, Any] = TTLCache(max_size=512, default_ttl_s=ttl_s)
        self._configure()

    def _configure(self) -> None:
        cur = self._conn.cursor()
        if self.db_path != ":memory:":
            cur.execute("PRAGMA journal_mode=WAL;")
            cur.execute("PRAGMA synchronous=NORMAL;")
        cur.execute("PRAGMA temp_store=MEMORY;")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS kv_cache (
                k TEXT PRIMARY KEY,
                v TEXT NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        self._conn.commit()

    def put(self, key: str, value: str) -> None:
        now = time.time()
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO kv_cache (k, v, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(k) DO UPDATE SET v = excluded.v, updated_at = excluded.updated_at
                """,
                (key, value, now),
            )
        self._cache.set(key, value)

    def get(self, key: str) -> tuple[str | None, bool]:
        cached = self._cache.get(key)
        if cached is not None:
            return str(cached), True
        cur = self._conn.execute("SELECT v FROM kv_cache WHERE k = ?", (key,))
        row = cur.fetchone()
        if row is None:
            return None, False
        val = str(row[0])
        self._cache.set(key, val)
        return val, False

    def close(self) -> None:
        self._conn.close()
