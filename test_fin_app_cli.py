import json
from fin_app_cli import run_app


def test_fin_app_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "app.db"))
    assert run_app(["summary", "--name", "nav", "--values", "10", "30"]) == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["summary"]["total"] == 40.0
    assert out["audit_count"] == 1
