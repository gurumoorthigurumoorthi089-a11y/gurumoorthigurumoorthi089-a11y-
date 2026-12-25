import json
from fin_import_cli import run_import_cli


def test_fin_import_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APP_DB_PATH", str(tmp_path / "import.db"))
    in_file = tmp_path / "events.jsonl"
    in_file.write_text('{"a": 1}\n{"a": 2}\n', encoding="utf-8")

    rc = run_import_cli(["--in-path", str(in_file), "--prefix", "ev"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out.strip())
    assert out["imported"] == 2
    assert out["elapsed_ms"] >= 0.0
