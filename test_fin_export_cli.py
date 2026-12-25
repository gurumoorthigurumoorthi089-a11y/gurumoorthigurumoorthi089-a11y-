import json
from fin_export_cli import run_export_cli


def test_fin_export_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "export.db"))
    out_file = tmp_path / "audit.jsonl"
    rc = run_export_cli(["--out", str(out_file)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["exported_count"] == 0
    assert out_file.exists()
