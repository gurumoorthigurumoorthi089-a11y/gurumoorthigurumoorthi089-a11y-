import argparse
import json
from typing import Sequence

from bench_runner import put_batch, timed
from fin_app import FinancialApp


def run_batch_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_batch_cli")
    parser.add_argument("--prefix", default="batch")
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args(list(argv) if argv is not None else None)

    app = FinancialApp.create()
    try:
        items = [(f"{args.prefix}:{i}", json.dumps({"index": i, "value": float(i)})) for i in range(max(0, args.count))]
        written, elapsed_ms = timed(lambda: put_batch(app.ctx.store, items))
        app.audit.record("batch_put", "fin_batch_cli", args.prefix, {"count": written, "elapsed_ms": round(elapsed_ms, 3)})
        print(json.dumps({"written": written, "elapsed_ms": round(elapsed_ms, 3)}, sort_keys=True))
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_batch_cli())
