import json
from fin_status_cli import run_status_cli


def test_fin_status_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "status.db"))
    rc = run_status_cli([])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["audit_count"] == 0
    assert out["stats"]["db_path"].endswith("status.db")
