import json
import pytest

from batch_engine import chunked, run_parallel_map


def test_parallel_map_ordered_and_errors():
    def fn(x: int) -> int:
        if x == 3:
            raise ValueError("bad three")
        return x * 10

    res = run_parallel_map([1, 2, 3, 4], fn, max_workers=2)
    assert res.items == [10, 20, 40]
    assert res.error_count == 1
    assert res.errors[0].index == 2
    payload = json.loads(res.to_json())
    assert payload["success_count"] == 3


def test_chunked_and_validation():
    assert chunked([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    with pytest.raises(ValueError):
        chunked([1, 2], 0)
    with pytest.raises(ValueError):
        run_parallel_map([1], lambda x: x, max_workers=0)
