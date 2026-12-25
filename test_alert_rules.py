import pytest
from alert_rules import AlertRule, evaluate_alerts


def test_evaluate_alerts_triggers_and_ignores():
    rules = [
        AlertRule("high_error_rate", "error_rate", "gt", 0.05, "critical"),
        AlertRule("low_hit_ratio", "cache_hit_ratio", "lt", 0.5, "warning"),
    ]
    events = evaluate_alerts(rules, {"error_rate": 0.12, "cache_hit_ratio": 0.8})
    assert len(events) == 1
    assert events[0].rule_name == "high_error_rate"
    assert events[0].severity == "critical"


def test_invalid_comparator_raises():
    with pytest.raises(ValueError):
        evaluate_alerts([AlertRule("bad", "x", "eq", 1.0)], {"x": 1.0})
