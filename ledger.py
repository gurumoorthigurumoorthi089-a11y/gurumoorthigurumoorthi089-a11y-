from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Entry:
    entry_id: str
    entry_date: date
    category: str
    entry_type: str  # "credit" or "debit"
    amount: float
    note: str = ""

    def __post_init__(self) -> None:
        if not self.entry_id.strip():
            raise ValueError("entry_id cannot be empty")
        if not self.category.strip():
            raise ValueError("category cannot be empty")
        if self.entry_type not in {"credit", "debit"}:
            raise ValueError("entry_type must be 'credit' or 'debit'")
        if isinstance(self.amount, bool) or not isinstance(self.amount, (int, float)):
            raise TypeError("amount must be numeric")
        if self.amount <= 0:
            raise ValueError("amount must be positive")


@dataclass
class Ledger:
    entries: list[Entry] = field(default_factory=list)

    def record(
        self,
        entry_id: str,
        entry_date: date | str,
        category: str,
        entry_type: str,
        amount: float,
        note: str = "",
    ) -> Entry:
        parsed_date = (
            date.fromisoformat(entry_date) if isinstance(entry_date, str) else entry_date
        )
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("amount must be numeric")
        entry = Entry(
            entry_id=entry_id,
            entry_date=parsed_date,
            category=category,
            entry_type=entry_type,
            amount=float(amount),
            note=note,
        )
        self.entries.append(entry)
        return entry

    def total_credits(self) -> float:
        return sum(e.amount for e in self.entries if e.entry_type == "credit")

    def total_debits(self) -> float:
        return sum(e.amount for e in self.entries if e.entry_type == "debit")

    def balance(self) -> float:
        return self.total_credits() - self.total_debits()

    def by_category(self) -> dict[str, float]:
        totals: dict[str, float] = {}
        for e in self.entries:
            signed = e.amount if e.entry_type == "credit" else -e.amount
            totals[e.category] = totals.get(e.category, 0.0) + signed
        return dict(sorted(totals.items()))

    def filter_entries(
        self,
        *,
        category: str | None = None,
        entry_type: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Entry]:
        result: list[Entry] = []
        for e in self.entries:
            if category is not None and e.category != category:
                continue
            if entry_type is not None and e.entry_type != entry_type:
                continue
            if start_date is not None and e.entry_date < start_date:
                continue
            if end_date is not None and e.entry_date > end_date:
                continue
            result.append(e)
        return result

    def export_csv(self, path: str | Path) -> Path:
        target = Path(path)
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["entry_id", "date", "category", "type", "amount", "note"])
            for e in self.entries:
                writer.writerow(
                    [
                        e.entry_id,
                        e.entry_date.isoformat(),
                        e.category,
                        e.entry_type,
                        f"{e.amount:.2f}",
                        e.note,
                    ]
                )
        return target

    def to_json(self) -> str:
        payload = {
            "credits": self.total_credits(),
            "debits": self.total_debits(),
            "balance": self.balance(),
            "by_category": self.by_category(),
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "date": e.entry_date.isoformat(),
                    "category": e.category,
                    "type": e.entry_type,
                    "amount": e.amount,
                    "note": e.note,
                }
                for e in self.entries
            ],
        }
        return json.dumps(payload, indent=2)

    @classmethod
    def from_entries(cls, entries: Iterable[Entry]) -> Ledger:
        return cls(entries=list(entries))
