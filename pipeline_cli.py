from _future_ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from typing import Sequence

from batch_engine import run_parallel_map
from fast_cache import TTLCache, make_payload_key
from report_builder import build_summary_report
from stats_report import summarize


@dataclass
class PipelineOutput:
    elapsed_ms: float
    cache_hit: bool
    summary: dict[str, object]
    markdown: str

    def to_json(self) -> str:
        return json.dumps(
            {
                "elapsed_ms": round(self.elapsed_ms, 3),
                "cache_hit": self.cache_hit,
                "summary": self.summary,
            },
            indent=2,
        )


_SHARED_CACHE: TTLCache[str, dict[str, object]] = TTLCache(max_size=256, default_ttl_s=60.0)


def run_fast_pipeline(
    values: Sequence[float],
    workers: int = 2,
    use_cache: bool = True,
) -> PipelineOutput:
    start = time.perf_counter()
    nums = [float(v) for v in values]
    key = make_payload_key("pipeline", {"values": nums, "workers": workers})

    if use_cache:
        cached = _SHARED_CACHE.get(key)
        if cached is not None:
            doc = build_summary_report("Fast Pipeline", cached, notes=["Served from TTLCache"])
            return PipelineOutput(
                elapsed_ms=(time.perf_counter() - start) * 1000.0,
                cache_hit=True,
                summary=cached,
                markdown=doc.to_markdown(),
            )

    batch = run_parallel_map(nums, lambda x: x * x, max_workers=workers)
    stats = summarize(nums)
    summary: dict[str, object] = {
        "count": stats.count,
        "mean": stats.mean,
        "median": stats.median,
        "squares_sum": sum(batch.items),
        "batch_errors": batch.error_count,
    }
    if use_cache:
        _SHARED_CACHE.set(key, summary)

    doc = build_summary_report("Fast Pipeline", summary, notes=["Computed via batch_engine"])
    return PipelineOutput(
        elapsed_ms=(time.perf_counter() - start) * 1000.0,
        cache_hit=False,
        summary=summary,
        markdown=doc.to_markdown(),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run cached parallel stats pipeline")
    parser.add_argument("values", nargs="+", type=float, help="Numeric values")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--no-cache", action="store_true")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args(argv)

    out = run_fast_pipeline(args.values, workers=args.workers, use_cache=not args.no_cache)
    print(out.markdown if args.markdown else out.to_json())
    return 0


if _name_ == "_main_":
    raise SystemExit(main())
