import argparse
import json
from pathlib import Path
from typing import Sequence

from fin_app import FinancialApp


def run_export_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_export_cli")
    parser.add_argument("--out", default="/tmp/fin_audit_export.jsonl")
    parser.add_argument("--actor", default="")
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        events = (
            app.audit.filter_by_actor(args.actor)
            if args.actor
            else app.audit._events
        )
        lines = [json.dumps(e, sort_keys=True) for e in events]
        content = "\n".join(lines) + ("\n" if lines else "")
        out_path = Path(args.out)
        out_path.write_text(content, encoding="utf-8")
        payload = {
            "path": str(out_path),
            "exported_count": len(lines),
            "bytes": len(content.encode("utf-8")),
        }
        print(json.dumps(payload, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_export_cli())
