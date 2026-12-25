import json
from health_check import check_sqlite, run_health_check


def test_health_check_repo_modules():
    report = run_health_check(".")
    assert report.sqlite_ok is True
    assert check_sqlite() is True
    assert len(report.modules) == 10
    assert report.ok is True
    payload = json.loads(report.to_json())
    assert payload["ok"] is True


def test_health_check_missing_module(tmp_path):
    report = run_health_check(tmp_path, modules=("missing_mod.py",))
    assert report.ok is False
    assert report.modules[0].exists is False
