import json
import pytest
from metrics_exporter import MetricsRegistry


def test_counters_gauges_and_formats():
    reg = MetricsRegistry()
    assert reg.inc("requests_total", 2, {"route": "/health"}) == 2.0
    assert reg.inc("requests_total", 3, {"route": "/health"}) == 5.0
    assert reg.set_gauge("cache_hit_ratio", 0.85) == 0.85

    prom = reg.to_prometheus()
    assert 'requests_total{route="/health"} 5.0' in prom
    assert "cache_hit_ratio 0.85" in prom

    snap = json.loads(reg.to_json())
    assert snap["sample_count"] == 3


def test_negative_counter_rejected():
    reg = MetricsRegistry()
    with pytest.raises(ValueError):
        reg.inc("bad_counter", -1)
