import json
from pipeline_cli import _SHARED_CACHE, main, run_fast_pipeline


def test_pipeline_cache_and_cli(capsys):
    _SHARED_CACHE.clear()
    first = run_fast_pipeline([2, 4, 6], workers=2)
    second = run_fast_pipeline([2, 4, 6], workers=2)
    assert first.cache_hit is False
    assert second.cache_hit is True
    assert first.summary["squares_sum"] == 56.0

    rc = main(["1", "2", "3", "--no-cache"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["count"] == 3
