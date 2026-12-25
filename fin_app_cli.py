import argparse
import json
from typing import Sequence

from fin_app import FinancialApp


def run_app(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_app_cli")
    parser.add_argument("command", choices=["status", "summary"])
    parser.add_argument("--name", default="portfolio")
    parser.add_argument("--values", nargs="*", type=float, default=[])
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        if args.command == "status":
            out = {"stats": app.router.stats(), "audit_count": len(app.audit._events)}
        else:
            out = {"summary": app.summarize_series(args.name, args.values), "audit_count": len(app.audit._events)}
        print(json.dumps(out, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_app())
