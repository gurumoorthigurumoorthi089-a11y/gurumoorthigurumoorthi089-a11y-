import json
from datetime import date
import pytest

from ledger import Ledger


def test_ledger_totals_and_filters():
    ledger = Ledger()
    ledger.record("E1", "2026-12-01", "salary", "credit", 5000, "Monthly pay")
    ledger.record("E2", "2026-12-05", "rent", "debit", 1500, "Apartment")
    ledger.record("E3", "2026-12-10", "groceries", "debit", 300)

    assert ledger.total_credits() == 5000.0
    assert ledger.total_debits() == 1800.0
    assert ledger.balance() == 3200.0
    assert ledger.by_category() == {
        "groceries": -300.0,
        "rent": -1500.0,
        "salary": 5000.0,
    }

    filtered = ledger.filter_entries(
        entry_type="debit",
        start_date=date(2026, 12, 6),
    )
    assert [e.entry_id for e in filtered] == ["E3"]

    data = json.loads(ledger.to_json())
    assert data["balance"] == 3200.0
    assert len(data["entries"]) == 3


def test_ledger_csv_export(tmp_path):
    ledger = Ledger()
    ledger.record("E1", date(2026, 12, 24), "bonus", "credit", 250.5)
    out = ledger.export_csv(tmp_path / "ledger.csv")
    content = out.read_text(encoding="utf-8")
    assert "entry_id,date,category,type,amount,note" in content
    assert "E1,2026-12-24,bonus,credit,250.50," in content


def test_ledger_validation():
    ledger = Ledger()
    with pytest.raises(ValueError):
        ledger.record("E1", "2026-12-01", "misc", "invalid", 10)
    with pytest.raises(ValueError):
        ledger.record("E1", "2026-12-01", "misc", "debit", 0)
    with pytest.raises(TypeError):
        ledger.record("E1", "2026-12-01", "misc", "credit", True)  # type: ignore[arg-type]
