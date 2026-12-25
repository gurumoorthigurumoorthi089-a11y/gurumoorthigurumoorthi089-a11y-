import json
from datetime import date
import pytest

from portfolio_engine import Portfolio, Position, compound_cagr, summarize_batches


def test_buy_sell_and_nav():
    pf = Portfolio(name="core", cash=10000.0)
    pf.buy("aapl", 20, 150.0)
    pf.buy("aapl", 10, 180.0)
    assert pf.positions["AAPL"].shares == 30.0
    assert pf.positions["AAPL"].avg_cost == 160.0
    assert pf.cash == 5200.0

    proceeds = pf.sell("AAPL", 10, 200.0)
    assert proceeds == 2000.0
    assert pf.positions["AAPL"].shares == 20.0
    assert pf.cash == 7200.0

    data = json.loads(pf.to_json(date(2026, 12, 25)))
    assert data["portfolio"] == "core"
    assert data["as_of"] == "2026-12-25"
    assert data["nav"] == 11200.0


def test_weights_allocation_and_rebalance():
    pf = Portfolio(name="balanced", cash=0.0)
    pf.upsert_position(Position("VTI", 50, 100.0, 100.0, "equity"))
    pf.upsert_position(Position("BND", 50, 100.0, 100.0, "bond"))
    assert pf.allocation_by_class() == {"bond": 5000.0, "equity": 5000.0}

    orders = pf.rebalance_orders({"VTI": 60.0, "BND": 40.0})
    assert orders == {"BND": -1000.0, "VTI": 1000.0}


def test_csv_export_and_cagr():
    pf = Portfolio(name="export_test", cash=500.0)
    pf.upsert_position(Position("MSFT", 2, 300.0, 350.0, "equity"))
    rows = summarize_batches([pf])
    assert rows[0]["nav"] == 1200.0
    assert round(compound_cagr(1000.0, 1331.0, 3.0), 2) == 10.0


def test_validation_guards():
    pf = Portfolio(cash=100.0)
    with pytest.raises(TypeError):
        pf.deposit(True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        pf.withdraw(500.0)
    with pytest.raises(ValueError):
        pf.rebalance_orders({"VTI": 50.0, "BND": 40.0})
