from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class SummaryStats:
    count: int
    total: float
    mean: float
    median: float
    minimum: float
    maximum: float
    variance: float
    std_dev: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "count": self.count,
            "total": self.total,
            "mean": self.mean,
            "median": self.median,
            "minimum": self.minimum,
            "maximum": self.maximum,
            "variance": self.variance,
            "std_dev": self.std_dev,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


def _validate_numbers(values: Iterable[float]) -> list[float]:
    numbers: list[float] = []
    for item in values:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"Expected numeric value, got {type(item).__name__}")
        if math.isnan(item) or math.isinf(item):
            raise ValueError("Values must be finite numbers")
        numbers.append(float(item))
    if not numbers:
        raise ValueError("Dataset cannot be empty")
    return numbers


def summarize(values: Iterable[float]) -> SummaryStats:
    numbers = _validate_numbers(values)
    sorted_nums = sorted(numbers)
    count = len(sorted_nums)
    total = sum(sorted_nums)
    mean_val = total / count

    mid = count // 2
    if count % 2 == 0:
        median_val = (sorted_nums[mid - 1] + sorted_nums[mid]) / 2
    else:
        median_val = sorted_nums[mid]

    variance_val = sum((x - mean_val) ** 2 for x in sorted_nums) / count
    std_dev_val = math.sqrt(variance_val)

    return SummaryStats(
        count=count,
        total=total,
        mean=mean_val,
        median=median_val,
        minimum=sorted_nums[0],
        maximum=sorted_nums[-1],
        variance=variance_val,
        std_dev=std_dev_val,
    )


def percentile(values: Iterable[float], pct: float) -> float:
    numbers = sorted(_validate_numbers(values))
    if not 0 <= pct <= 100:
        raise ValueError("Percentile must be between 0 and 100")
    if len(numbers) == 1:
        return numbers[0]
    rank = (pct / 100) * (len(numbers) - 1)
    lower = math.floor(rank)
    upper = math.ceil(rank)
    if lower == upper:
        return numbers[lower]
    weight = rank - lower
    return numbers[lower] * (1 - weight) + numbers[upper] * weight


def normalize_min_max(values: Iterable[float]) -> list[float]:
    numbers = _validate_numbers(values)
    low = min(numbers)
    high = max(numbers)
    if low == high:
        return [0.0 for _ in numbers]
    span = high - low
    return [(x - low) / span for x in numbers]


def moving_average(values: Iterable[float], window: int) -> list[float]:
    numbers = _validate_numbers(values)
    if isinstance(window, bool) or not isinstance(window, int) or window <= 0:
        raise ValueError("Window must be a positive integer")
    if window > len(numbers):
        raise ValueError("Window cannot exceed dataset length")
    running_sum = sum(numbers[:window])
    result = [running_sum / window]
    for i in range(window, len(numbers)):
        running_sum += numbers[i] - numbers[i - window]
        result.append(running_sum / window)
    return result
