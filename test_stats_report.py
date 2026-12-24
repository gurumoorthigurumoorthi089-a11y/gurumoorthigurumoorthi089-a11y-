import json
import pytest

from stats_report import (
    moving_average,
    normalize_min_max,
    percentile,
    summarize,
)


def test_summarize_odd_and_even_counts():
    odd = summarize([10, 2, 6, 4, 8])
    assert odd.count == 5
    assert odd.total == 30.0
    assert odd.mean == 6.0
    assert odd.median == 6.0
    assert odd.minimum == 2.0
    assert odd.maximum == 10.0
    assert odd.variance == 8.0

    even = summarize([4, 2, 8, 6])
    assert even.median == 5.0
    payload = json.loads(even.to_json())
    assert payload["count"] == 4


def test_percentile_and_normalization():
    data = [10, 20, 30, 40, 50]
    assert percentile(data, 0) == 10.0
    assert percentile(data, 50) == 30.0
    assert percentile(data, 100) == 50.0
    assert percentile(data, 25) == 20.0
    assert normalize_min_max(data) == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert normalize_min_max([7, 7, 7]) == [0.0, 0.0, 0.0]


def test_moving_average():
    assert moving_average([2, 4, 6, 8, 10], 2) == [3.0, 5.0, 7.0, 9.0]
    assert moving_average([5, 15, 25], 3) == [15.0]


def test_validation_errors():
    with pytest.raises(ValueError):
        summarize([])
    with pytest.raises(TypeError):
        summarize([1, True])  # type: ignore[list-item]
    with pytest.raises(ValueError):
        summarize([float("nan")])
    with pytest.raises(ValueError):
        percentile([1, 2, 3], 150)
    with pytest.raises(ValueError):
        moving_average([1, 2], 5)
