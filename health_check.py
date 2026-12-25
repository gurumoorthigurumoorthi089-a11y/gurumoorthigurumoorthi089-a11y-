import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ModuleStatus:
    name: str
    exists: bool
    bytes_size: int


@dataclass
class HealthReport:
    ok: bool
    elapsed_ms: float
    sqlite_ok: bool
    modules: list[ModuleStatus]

    def to_json(self) -> str:
        return json.dumps(
            {
                "ok": self.ok,
                "elapsed_ms": round(self.elapsed_ms, 3),
                "sqlite_ok": self.sqlite_ok,
                "modules": [
                    {
                        "name": m.name,
                        "exists": m.exists,
                        "bytes_size": m.bytes_size,
                    }
                    for m in self.modules
                ],
            },
            indent=2,
        )


DEFAULT_MODULES = (
    "calc.py",
    "stats_report.py",
    "ledger.py",
    "portfolio_engine.py",
    "workflow_runner.py",
    "report_builder.py",
    "fast_cache.py",
    "batch_engine.py",
    "pipeline_cli.py",
    "sqlite_store.py",
)


def check_sqlite(db_path: str | Path = ":memory:") -> bool:
    conn = sqlite3.connect(str(db_path))
    try:
        row = conn.execute("SELECT 1").fetchone()
        return row is not None and row[0] == 1
    finally:
        conn.close()


def run_health_check(
    base_dir: str | Path = ".",
    modules: tuple[str, ...] = DEFAULT_MODULES,
) -> HealthReport:
    start = time.perf_counter()
    root = Path(base_dir)
    statuses: list[ModuleStatus] = []
    for name in modules:
        path = root / name
        if path.exists():
            statuses.append(ModuleStatus(name=name, exists=True, bytes_size=path.stat().st_size))
        else:
            statuses.append(ModuleStatus(name=name, exists=False, bytes_size=0))

    sqlite_ok = check_sqlite()
    ok = sqlite_ok and all(m.exists for m in statuses)
    return HealthReport(
        ok=ok,
        elapsed_ms=(time.perf_counter() - start) * 1000.0,
        sqlite_ok=sqlite_ok,
        modules=statuses,
    )
