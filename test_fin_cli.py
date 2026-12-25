import json
from fin_cli import run_cli


def test_fin_cli_summary(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "cli.db"))
    rc = run_cli(["--name", "nav", "--values", "10", "20", "30"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["total"] == 60.0
    assert out["cache_hit"] == 0.0
