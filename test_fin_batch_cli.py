import json
from fin_batch_cli import run_batch_cli


def test_fin_batch_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "batch.db"))
    rc = run_batch_cli(["--prefix", "nav", "--count", "25"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["written"] == 25
    assert out["elapsed_ms"] >= 0.0
