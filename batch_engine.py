from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Any, Callable, Generic, Iterable, TypeVar

T = TypeVar("T")
R = TypeVar("R")


@dataclass
class BatchError:
    index: int
    error_type: str
    message: str


@dataclass
class BatchResult(Generic[R]):
    items: list[R] = field(default_factory=list)
    errors: list[BatchError] = field(default_factory=list)
    elapsed_ms: float = 0.0

    @property
    def success_count(self) -> int:
        return len(self.items)

    @property
    def error_count(self) -> int:
        return len(self.errors)

    def to_json(self) -> str:
        return json.dumps(
            {
                "success_count": self.success_count,
                "error_count": self.error_count,
                "elapsed_ms": round(self.elapsed_ms, 3),
                "errors": [vars(e) for e in self.errors],
            },
            indent=2,
        )


def run_parallel_map(
    items: Iterable[T],
    worker: Callable[[T], R],
    max_workers: int = 4,
    ordered: bool = True,
) -> BatchResult[R]:
    if isinstance(max_workers, bool) or not isinstance(max_workers, int) or max_workers <= 0:
        raise ValueError("max_workers must be a positive integer")

    indexed = list(enumerate(items))
    if not indexed:
        return BatchResult()

    start = time.perf_counter()
    results_map: dict[int, R] = {}
    errors: list[BatchError] = []

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_to_idx = {pool.submit(worker, item): idx for idx, item in indexed}
        for future in as_completed(future_to_idx):
            idx = future_to_idx[future]
            try:
                results_map[idx] = future.result()
            except Exception as exc:  # noqa: BLE001
                errors.append(
                    BatchError(index=idx, error_type=type(exc).__name__, message=str(exc))
                )

    ordered_items = (
        [results_map[i] for i in sorted(results_map)]
        if ordered
        else list(results_map.values())
    )
    errors.sort(key=lambda e: e.index)
    return BatchResult(
        items=ordered_items,
        errors=errors,
        elapsed_ms=(time.perf_counter() - start) * 1000.0,
    )


def chunked(items: Iterable[T], size: int) -> list[list[T]]:
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise ValueError("size must be a positive integer")
    seq = list(items)
    return [seq[i : i + size] for i in range(0, len(seq), size)]
