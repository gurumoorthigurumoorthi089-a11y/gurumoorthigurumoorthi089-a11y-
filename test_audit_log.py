import json
import pytest
from audit_log import AuditLog


def test_record_filter_and_jsonl():
    log = AuditLog()
    log.record("merge_pr", "gurumoorthi", "pr/19", {"sha": "0ee038d"})
    log.record("run_bench", "ci", "bench_runner.py")

    mine = log.filter_by_actor("gurumoorthi")
    assert len(mine) == 1
    assert mine[0].target == "pr/19"

    lines = log.to_jsonl().strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["action"] == "merge_pr"


def test_empty_fields_rejected():
    log = AuditLog()
    with pytest.raises(ValueError):
        log.record("", "actor", "target")
