from typing import Any, Callable

from speed_up import RuntimeContext, optimize_sqlite_conn


class QueryRouter:
    def __init__(self, ctx: RuntimeContext) -> None:
        self.ctx = ctx
        optimize_sqlite_conn(self.ctx.store._conn)

    def fetch_or_compute(
        self,
        key: str,
        compute_fn: Callable[[], str],
    ) -> tuple[str, bool]:
        cached, hit = self.ctx.store.get(key)
        if hit and cached is not None:
            return cached, True
        value = str(compute_fn())
        self.ctx.store.put(key, value)
        return value, False

    def invalidate(self, key: str) -> None:
        cache = self.ctx.store._cache
        cache._store.pop(key, None)  # type: ignore[attr-defined]

    def stats(self) -> dict[str, Any]:
        return {
            "env": self.ctx.config.env,
            "db_path": self.ctx.config.db_path,
            "cache_ttl_s": self.ctx.config.cache_ttl_s,
        }
