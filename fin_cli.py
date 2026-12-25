import argparse
import json
from typing import Sequence

from fin_app import FinancialApp


def run_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_cli")
    parser.add_argument("--name", default="default")
    parser.add_argument("--values", nargs="*", type=float, default=[])
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        summary = app.summarize_series(args.name, args.values)
        print(json.dumps(summary, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_cli())
