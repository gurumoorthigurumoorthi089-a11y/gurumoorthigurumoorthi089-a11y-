import json
from fin_summary_cli import run_summary_cli


def test_fin_summary_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "summary.db"))
    rc = run_summary_cli(["--name", "nav", "--values", "5", "15", "20"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["summary"]["total"] == 40.0
    assert out["audit_count"] == 1
    assert out["stats"]["db_path"].endswith("summary.db")
