import json
from dataclasses import dataclass

from audit_log import AuditLog
from query_router import QueryRouter
from speed_up import RuntimeContext


@dataclass
class FinancialApp:
    ctx: RuntimeContext
    router: QueryRouter
    audit: AuditLog

    @classmethod
    def create(cls) -> "FinancialApp":
        ctx = RuntimeContext.from_env()
        return cls(ctx=ctx, router=QueryRouter(ctx), audit=AuditLog())

    def summarize_series(self, name: str, values: list[float]) -> dict[str, float]:
        key = f"summary:{name}"

        def compute() -> str:
            total = sum(values)
            avg = total / len(values) if values else 0.0
            return json.dumps({"count": len(values), "total": total, "avg": avg})

        raw, hit = self.router.fetch_or_compute(key, compute)
        self.audit.record("summarize", "fin_app", name, {"cache_hit": hit})
        parsed = json.loads(raw)
        return {
            "count": float(parsed["count"]),
            "total": float(parsed["total"]),
            "avg": float(parsed["avg"]),
            "cache_hit": 1.0 if hit else 0.0,
        }

    def close(self) -> None:
        self.ctx.close()
