from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class Section:
    title: str
    rows: list[dict[str, Any]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def add_row(self, **kwargs: Any) -> None:
        self.rows.append(dict(kwargs))

    def add_note(self, text: str) -> None:
        cleaned = text.strip()
        if cleaned:
            self.notes.append(cleaned)


@dataclass
class ReportDocument:
    title: str
    owner: str = "GURUMOORTHI"
    generated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    sections: list[Section] = field(default_factory=list)

    def section(self, title: str) -> Section:
        for sec in self.sections:
            if sec.title == title:
                return sec
        sec = Section(title=title)
        self.sections.append(sec)
        return sec

    def total_rows(self) -> int:
        return sum(len(s.rows) for s in self.sections)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "owner": self.owner,
            "generated_at": self.generated_at,
            "total_rows": self.total_rows(),
            "sections": [
                {
                    "title": s.title,
                    "row_count": len(s.rows),
                    "rows": s.rows,
                    "notes": s.notes,
                }
                for s in self.sections
            ],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def to_markdown(self) -> str:
        lines: list[str] = [
            f"# {self.title}",
            "",
            f"- **Owner:** {self.owner}",
            f"- **Generated:** {self.generated_at}",
            f"- **Total Rows:** {self.total_rows()}",
            "",
        ]
        for sec in self.sections:
            lines.append(f"## {sec.title}")
            lines.append("")
            for note in sec.notes:
                lines.append(f"> {note}")
            if sec.notes:
                lines.append("")
            if sec.rows:
                headers: list[str] = []
                for row in sec.rows:
                    for key in row:
                        if key not in headers:
                            headers.append(key)
                lines.append("| " + " | ".join(headers) + " |")
                lines.append("| " + " | ".join("---" for _ in headers) + " |")
                for row in sec.rows:
                    vals = [str(row.get(h, "")) for h in headers]
                    lines.append("| " + " | ".join(vals) + " |")
                lines.append("")
        return "\n".join(lines).strip() + "\n"

    def write_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.write_text(self.to_json(), encoding="utf-8")
        return target

    def write_markdown(self, path: str | Path) -> Path:
        target = Path(path)
        target.write_text(self.to_markdown(), encoding="utf-8")
        return target

    def export_section_csv(self, section_title: str, path: str | Path) -> Path:
        sec = self.section(section_title)
        target = Path(path)
        headers: list[str] = []
        for row in sec.rows:
            for key in row:
                if key not in headers:
                    headers.append(key)
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            if headers:
                writer.writeheader()
                for row in sec.rows:
                    writer.writerow(row)
        return target


def build_summary_report(
    title: str,
    metrics: dict[str, Any],
    notes: list[str] | None = None,
) -> ReportDocument:
    doc = ReportDocument(title=title)
    sec = doc.section("Metrics")
    for key, value in sorted(metrics.items()):
        sec.add_row(metric=key, value=value)
    for note in notes or []:
        sec.add_note(note)
    return doc
