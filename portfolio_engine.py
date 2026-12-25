from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Position:
    symbol: str
    shares: float
    avg_cost: float
    current_price: float
    asset_class: str = "equity"

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError("symbol cannot be empty")
        if not self.asset_class.strip():
            raise ValueError("asset_class cannot be empty")
        for label, val in (
            ("shares", self.shares),
            ("avg_cost", self.avg_cost),
            ("current_price", self.current_price),
        ):
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise TypeError(f"{label} must be numeric")
            if math.isnan(val) or math.isinf(val):
                raise ValueError(f"{label} must be finite")
        if self.shares <= 0:
            raise ValueError("shares must be positive")
        if self.avg_cost < 0 or self.current_price < 0:
            raise ValueError("prices cannot be negative")

    @property
    def cost_basis(self) -> float:
        return self.shares * self.avg_cost

    @property
    def market_value(self) -> float:
        return self.shares * self.current_price

    @property
    def unrealized_pnl(self) -> float:
        return self.market_value - self.cost_basis

    @property
    def return_pct(self) -> float:
        if self.cost_basis == 0:
            return 0.0
        return (self.unrealized_pnl / self.cost_basis) * 100.0


@dataclass
class Portfolio:
    name: str = "main"
    positions: dict[str, Position] = field(default_factory=dict)
    cash: float = 0.0

    def __post_init__(self) -> None:
        if isinstance(self.cash, bool) or not isinstance(self.cash, (int, float)):
            raise TypeError("cash must be numeric")
        if math.isnan(self.cash) or math.isinf(self.cash):
            raise ValueError("cash must be finite")
        self.cash = float(self.cash)

    def deposit(self, amount: float) -> float:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("amount must be numeric")
        if amount <= 0:
            raise ValueError("deposit amount must be positive")
        self.cash += float(amount)
        return self.cash

    def withdraw(self, amount: float) -> float:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("amount must be numeric")
        if amount <= 0:
            raise ValueError("withdrawal amount must be positive")
        if amount > self.cash:
            raise ValueError("insufficient cash balance")
        self.cash -= float(amount)
        return self.cash

    def upsert_position(self, position: Position) -> None:
        key = position.symbol.upper().strip()
        self.positions[key] = Position(
            symbol=key,
            shares=float(position.shares),
            avg_cost=float(position.avg_cost),
            current_price=float(position.current_price),
            asset_class=position.asset_class.strip().lower(),
        )

    def buy(self, symbol: str, shares: float, price: float, asset_class: str = "equity") -> Position:
        for label, val in (("shares", shares), ("price", price)):
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise TypeError(f"{label} must be numeric")
        if shares <= 0 or price < 0:
            raise ValueError("shares must be positive and price non-negative")
        total_cost = float(shares) * float(price)
        if total_cost > self.cash:
            raise ValueError("insufficient cash to buy position")

        key = symbol.upper().strip()
        existing = self.positions.get(key)
        if existing is None:
            pos = Position(key, float(shares), float(price), float(price), asset_class)
        else:
            new_shares = existing.shares + float(shares)
            new_avg = (existing.cost_basis + total_cost) / new_shares
            pos = Position(key, new_shares, new_avg, float(price), existing.asset_class)

        self.cash -= total_cost
        self.positions[key] = pos
        return pos

    def sell(self, symbol: str, shares: float, price: float | None = None) -> float:
        if isinstance(shares, bool) or not isinstance(shares, (int, float)):
            raise TypeError("shares must be numeric")
        key = symbol.upper().strip()
        if key not in self.positions:
            raise KeyError(f"position not found: {key}")
        existing = self.positions[key]
        if shares <= 0 or shares > existing.shares:
            raise ValueError("invalid sell share quantity")

        exec_price = existing.current_price if price is None else float(price)
        proceeds = float(shares) * exec_price
        self.cash += proceeds

        remaining = existing.shares - float(shares)
        if remaining == 0:
            del self.positions[key]
        else:
            self.positions[key] = Position(
                symbol=key,
                shares=remaining,
                avg_cost=existing.avg_cost,
                current_price=exec_price,
                asset_class=existing.asset_class,
            )
        return proceeds

    def total_market_value(self) -> float:
        return sum(p.market_value for p in self.positions.values())

    def total_cost_basis(self) -> float:
        return sum(p.cost_basis for p in self.positions.values())

    def total_nav(self) -> float:
        return self.cash + self.total_market_value()

    def weights(self) -> dict[str, float]:
        nav = self.total_nav()
        if nav <= 0:
            return {sym: 0.0 for sym in sorted(self.positions)}
        return {
            sym: (pos.market_value / nav) * 100.0
            for sym, pos in sorted(self.positions.items())
        }

    def allocation_by_class(self) -> dict[str, float]:
        totals: dict[str, float] = {}
        for pos in self.positions.values():
            totals[pos.asset_class] = totals.get(pos.asset_class, 0.0) + pos.market_value
        if self.cash > 0:
            totals["cash"] = totals.get("cash", 0.0) + self.cash
        return dict(sorted(totals.items()))

    def rebalance_orders(self, target_weights: dict[str, float]) -> dict[str, float]:
        total_pct = sum(target_weights.values())
        if not math.isclose(total_pct, 100.0, rel_tol=1e-6, abs_tol=1e-6):
            raise ValueError("target_weights must sum to 100.0")
        nav = self.total_nav()
        orders: dict[str, float] = {}
        all_keys = sorted(set(self.positions) | {k.upper().strip() for k in target_weights})
        normalized_targets = {k.upper().strip(): v for k, v in target_weights.items()}
        for sym in all_keys:
            current_val = self.positions[sym].market_value if sym in self.positions else 0.0
            target_val = nav * (normalized_targets.get(sym, 0.0) / 100.0)
            delta = round(target_val - current_val, 2)
            if delta != 0.0:
                orders[sym] = delta
        return orders

    def export_csv(self, path: str | Path) -> Path:
        target = Path(path)
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                ["symbol", "asset_class", "shares", "avg_cost", "current_price", "market_value", "pnl"]
            )
            for sym in sorted(self.positions):
                p = self.positions[sym]
                writer.writerow(
                    [
                        p.symbol,
                        p.asset_class,
                        f"{p.shares:.4f}",
                        f"{p.avg_cost:.2f}",
                        f"{p.current_price:.2f}",
                        f"{p.market_value:.2f}",
                        f"{p.unrealized_pnl:.2f}",
                    ]
                )
        return target

    def to_json(self, report_date: date | None = None) -> str:
        payload = {
            "portfolio": self.name,
            "as_of": (report_date or date.today()).isoformat(),
            "cash": round(self.cash, 2),
            "positions_value": round(self.total_market_value(), 2),
            "nav": round(self.total_nav(), 2),
            "allocation": self.allocation_by_class(),
            "weights_pct": {k: round(v, 2) for k, v in self.weights().items()},
        }
        return json.dumps(payload, indent=2)


def compound_cagr(start_value: float, end_value: float, years: float) -> float:
    if start_value <= 0 or end_value < 0 or years <= 0:
        raise ValueError("invalid CAGR parameters")
    return ((end_value / start_value) ** (1.0 / years) - 1.0) * 100.0


def summarize_batches(batches: Iterable[Portfolio]) -> list[dict[str, float | str]]:
    rows: list[dict[str, float | str]] = []
    for pf in batches:
        rows.append(
            {
                "name": pf.name,
                "cash": pf.cash,
                "market_value": pf.total_market_value(),
                "nav": pf.total_nav(),
            }
        )
    return rows
