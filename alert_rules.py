from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class AlertRule:
    name: str
    metric: str
    comparator: str
    threshold: float
    severity: str = "warning"


@dataclass(frozen=True)
class AlertEvent:
    rule_name: str
    metric: str
    value: float
    threshold: float
    severity: str


COMPARATORS: dict[str, Callable[[float, float], bool]] = {
    "gt": lambda v, t: v > t,
    "gte": lambda v, t: v >= t,
    "lt": lambda v, t: v < t,
    "lte": lambda v, t: v <= t,
}


def evaluate_alerts(
    rules: list[AlertRule],
    metrics: dict[str, float],
) -> list[AlertEvent]:
    fired: list[AlertEvent] = []
    for rule in rules:
        if rule.comparator not in COMPARATORS:
            raise ValueError(f"Unsupported comparator: {rule.comparator}")
        if rule.metric not in metrics:
            continue
        value = float(metrics[rule.metric])
        if COMPARATORS[rule.comparator](value, float(rule.threshold)):
            fired.append(
                AlertEvent(
                    rule_name=rule.name,
                    metric=rule.metric,
                    value=value,
                    threshold=float(rule.threshold),
                    severity=rule.severity,
                )
            )
    return fired
