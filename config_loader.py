import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    env: str = "dev"
    db_path: str = ":memory:"
    cache_ttl_s: float = 30.0
    max_workers: int = 2

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            env=os.getenv("APP_ENV", "dev"),
            db_path=os.getenv("APP_DB_PATH", ":memory:"),
            cache_ttl_s=float(os.getenv("APP_CACHE_TTL_S", "30.0")),
            max_workers=max(1, int(os.getenv("APP_MAX_WORKERS", "2"))),
        )

    @classmethod
    def from_json_file(cls, path: str | Path) -> "AppConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            env=str(data.get("env", "dev")),
            db_path=str(data.get("db_path", ":memory:")),
            cache_ttl_s=float(data.get("cache_ttl_s", 30.0)),
            max_workers=max(1, int(data.get("max_workers", 2))),
        )
