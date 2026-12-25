import argparse
import json
from pathlib import Path
from typing import Sequence

from bench_runner import put_batch, timed
from fin_app import FinancialApp


def run_import_cli(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fin_import_cli")
    parser.add_argument("--in-path", required=True)
    parser.add_argument("--prefix", default="imported")
    args = parser.parse_args(list(argv) if argv is not None else None)

    raw_lines = Path(args.in_path).read_text(encoding="utf-8").splitlines()
    items: list[tuple[str, str]] = []
    for idx, line in enumerate(raw_lines):
        if not line.strip():
            continue
        items.append((f"{args.prefix}:{idx}", line))

    app = FinancialApp.create()
    try:
        written, elapsed_ms = timed(lambda: put_batch(app.ctx.store, items))
        app.audit.record(
            "jsonl_import",
            "fin_import_cli",
            args.prefix,
            {"count": written, "elapsed_ms": round(elapsed_ms, 3)},
        )
        print(
            json.dumps(
                {"imported": written, "elapsed_ms": round(elapsed_ms, 3)},
                sort_keys=True,
            )
        )
        return 0
    finally:
        app.close()


if __name__ == "__main__":
    raise SystemExit(run_import_cli())
