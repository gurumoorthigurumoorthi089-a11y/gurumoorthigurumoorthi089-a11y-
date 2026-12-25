import sqlite3
from dataclasses import dataclass

from bench_runner import benchmark_store_reads
from config_loader import AppConfig
from perf_store import FastQueryStore


@dataclass
class RuntimeContext:
    config: AppConfig
    store: FastQueryStore

    @classmethod
    def from_env(cls) -> "RuntimeContext":
        cfg = AppConfig.from_env()
        store = FastQueryStore(cfg.db_path, ttl_s=cfg.cache_ttl_s)
        return cls(config=cfg, store=store)

    def close(self) -> None:
        self.store.close()


def optimize_sqlite_conn(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("PRAGMA cache_size=-16000;")
    cur.execute("PRAGMA temp_store=MEMORY;")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_kv_updated ON kv_cache(updated_at);")
    conn.commit()


def quick_perf_summary(count: int = 200) -> dict[str, float]:
    return benchmark_store_reads(count=count)
