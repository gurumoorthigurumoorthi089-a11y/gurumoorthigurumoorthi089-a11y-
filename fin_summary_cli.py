import argparse
import json
from typing import Sequence

from fin_app import FinancialApp


def run_summary_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_summary_cli")
    parser.add_argument("--name", default="portfolio")
    parser.add_argument("--values", nargs="*", type=float, default=[])
    parser.add_argument("--actor", default="")
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        summary = app.summarize_series(args.name, args.values)
        events = (
            app.audit.filter_by_actor(args.actor)
            if args.actor
            else app.audit._events
        )
        payload = {
            "summary": summary,
            "stats": app.router.stats(),
            "audit_count": len(events),
        }
        print(json.dumps(payload, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_summary_cli())
