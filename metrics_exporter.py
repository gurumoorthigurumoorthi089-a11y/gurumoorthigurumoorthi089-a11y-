import json
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MetricSample:
    name: str
    value: float
    labels: dict[str, str] = field(default_factory=dict)
    timestamp_s: float = field(default_factory=time.time)


class MetricsRegistry:
    def __init__(self) -> None:
        self._counters: dict[str, float] = {}
        self._gauges: dict[str, float] = {}
        self._samples: list[MetricSample] = []

    def inc(self, name: str, amount: float = 1.0, labels: dict[str, str] | None = None) -> float:
        if amount < 0:
            raise ValueError("counter increment cannot be negative")
        key = self._key(name, labels)
        self._counters[key] = self._counters.get(key, 0.0) + float(amount)
        self._samples.append(MetricSample(name=name, value=self._counters[key], labels=dict(labels or {})))
        return self._counters[key]

    def set_gauge(self, name: str, value: float, labels: dict[str, str] | None = None) -> float:
        key = self._key(name, labels)
        self._gauges[key] = float(value)
        self._samples.append(MetricSample(name=name, value=float(value), labels=dict(labels or {})))
        return self._gauges[key]

    @staticmethod
    def _key(name: str, labels: dict[str, str] | None) -> str:
        if not labels:
            return name
        parts = ",".join(f'{k}="{v}"' for k, v in sorted(labels.items()))
        return f"{name}{{{parts}}}"

    def snapshot(self) -> dict[str, Any]:
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "sample_count": len(self._samples),
        }

    def to_prometheus(self) -> str:
        lines: list[str] = []
        for k, v in sorted(self._counters.items()):
            lines.append(f"# TYPE {k.split('{')[0]} counter")
            lines.append(f"{k} {v}")
        for k, v in sorted(self._gauges.items()):
            lines.append(f"# TYPE {k.split('{')[0]} gauge")
            lines.append(f"{k} {v}")
        return "\n".join(lines) + ("\n" if lines else "")

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), indent=2)
