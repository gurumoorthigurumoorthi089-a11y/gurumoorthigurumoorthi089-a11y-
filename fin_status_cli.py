import argparse
import json
from typing import Sequence

from fin_app import FinancialApp


def run_status_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_status_cli")
    parser.add_argument("--actor", default="")
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        events = (
            app.audit.filter_by_actor(args.actor)
            if args.actor
            else app.audit._events
        )
        payload = {
            "stats": app.router.stats(),
            "audit_count": len(events),
            "jsonl_bytes": len(app.audit.to_jsonl().encode("utf-8")),
        }
        print(json.dumps(payload, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_status_cli())
