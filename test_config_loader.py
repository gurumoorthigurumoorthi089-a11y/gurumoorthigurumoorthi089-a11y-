import json
from config_loader import AppConfig


def test_config_from_env(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("APP_MAX_WORKERS", "4")
    cfg = AppConfig.from_env()
    assert cfg.env == "prod"
    assert cfg.max_workers == 4


def test_config_from_json_file(tmp_path):
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps({"env": "staging", "cache_ttl_s": 12.5}), encoding="utf-8")
    cfg = AppConfig.from_json_file(p)
    assert cfg.env == "staging"
    assert cfg.cache_ttl_s == 12.5
