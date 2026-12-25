import json
from report_builder import ReportDocument, build_summary_report


def test_markdown_json_and_csv_exports(tmp_path):
    doc = ReportDocument(title="Weekly Audit", generated_at="2026-12-25T00:00:00Z")
    sec = doc.section("Modules")
    sec.add_note("All checks green")
    sec.add_row(module="calc.py", status="ok", tests=4)
    sec.add_row(module="workflow_runner.py", status="ok", tests=3)

    md = doc.to_markdown()
    assert "# Weekly Audit" in md
    assert "| module | status | tests |" in md
    assert "| calc.py | ok | 4 |" in md

    json_path = doc.write_json(tmp_path / "report.json")
    parsed = json.loads(json_path.read_text(encoding="utf-8"))
    assert parsed["total_rows"] == 2

    csv_path = doc.export_section_csv("Modules", tmp_path / "modules.csv")
    csv_text = csv_path.read_text(encoding="utf-8")
    assert "workflow_runner.py,ok,3" in csv_text


def test_build_summary_report():
    doc = build_summary_report(
        "Portfolio Snapshot",
        {"nav": 12500.0, "cash": 2500.0},
        notes=["Rebalanced on schedule"],
    )
    assert doc.total_rows() == 2
    assert "Rebalanced on schedule" in doc.to_markdown()
