import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Record:
    key: str
    namespace: str
    payload: dict[str, Any]


class SQLiteStore:
    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS records (
                    namespace TEXT NOT NULL,
                    key TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    PRIMARY KEY (namespace, key)
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_records_ns ON records(namespace)"
            )

    def upsert(self, namespace: str, key: str, payload: dict[str, Any]) -> None:
        if not namespace.strip() or not key.strip():
            raise ValueError("namespace and key cannot be empty")
        serialized = json.dumps(payload, sort_keys=True, default=str)
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO records (namespace, key, payload_json)
                VALUES (?, ?, ?)
                ON CONFLICT(namespace, key) DO UPDATE SET payload_json = excluded.payload_json
                """,
                (namespace, key, serialized),
            )

    def upsert_many(self, rows: list[Record]) -> int:
        if not rows:
            return 0
        params = [
            (r.namespace, r.key, json.dumps(r.payload, sort_keys=True, default=str))
            for r in rows
        ]
        with self._conn:
            self._conn.executemany(
                """
                INSERT INTO records (namespace, key, payload_json)
                VALUES (?, ?, ?)
                ON CONFLICT(namespace, key) DO UPDATE SET payload_json = excluded.payload_json
                """,
                params,
            )
        return len(params)

    def get(self, namespace: str, key: str) -> dict[str, Any] | None:
        cur = self._conn.execute(
            "SELECT payload_json FROM records WHERE namespace = ? AND key = ?",
            (namespace, key),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return json.loads(row["payload_json"])

    def list_namespace(self, namespace: str) -> list[Record]:
        cur = self._conn.execute(
            "SELECT namespace, key, payload_json FROM records WHERE namespace = ? ORDER BY key",
            (namespace,),
        )
        return [
            Record(
                namespace=r["namespace"],
                key=r["key"],
                payload=json.loads(r["payload_json"]),
            )
            for r in cur.fetchall()
        ]

    def delete(self, namespace: str, key: str) -> bool:
        with self._conn:
            cur = self._conn.execute(
                "DELETE FROM records WHERE namespace = ? AND key = ?",
                (namespace, key),
            )
        return cur.rowcount > 0

    def count(self, namespace: str | None = None) -> int:
        if namespace is None:
            cur = self._conn.execute("SELECT COUNT(*) AS cnt FROM records")
        else:
            cur = self._conn.execute(
                "SELECT COUNT(*) AS cnt FROM records WHERE namespace = ?",
                (namespace,),
            )
        return int(cur.fetchone()["cnt"])

    def close(self) -> None:
        self._conn.close()
