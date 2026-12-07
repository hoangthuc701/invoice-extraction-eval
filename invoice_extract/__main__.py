"""Command line.

  python -m invoice_extract eval --split dev           # score on labelled docs, write reports/
  python -m invoice_extract process <file|folder|.eml> # ingest into the review queue
  python -m invoice_extract serve                      # review UI on http://127.0.0.1:8000
  python -m invoice_extract export out.csv             # approved invoices as CSV
  python -m invoice_extract ping                       # one tiny call to check the API settings
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="invoice_extract")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ev = sub.add_parser("eval")
    ev.add_argument("--split", choices=["dev", "dev_hard", "test", "real_photo", "real_photo_fresh", "real_photo_3"], default="dev")
    ev.add_argument("--limit", type=int)
    ev.add_argument("--workers", type=int, default=4)
    ev.add_argument("--rerun", action="store_true", help="ignore cached model replies")
    pr = sub.add_parser("process")
    pr.add_argument("path", type=Path)
    sv = sub.add_parser("serve")
    sv.add_argument("--port", type=int, default=8000)
    ex = sub.add_parser("export")
    ex.add_argument("out", type=Path)
    sub.add_parser("ping")
    args = ap.parse_args(argv)

    if args.cmd == "eval":
        from .evaluate import evaluate

        if args.split == "test":
            print("Running the held-out TEST split. Do not tune prompts or rules on what you see here.")
        out = evaluate(args.split, rerun=args.rerun, workers=args.workers, limit=args.limit)
        text = out.read_text("utf-8")
        print(text.split("## Accuracy per field")[0])
        print(f"full report: {out}")
    elif args.cmd == "process":
        from .app import store  # same database as the UI
        from .intake import ingest_path
        from .providers import Settings

        if not args.path.exists():
            sys.exit(f"not found: {args.path}")
        ingest_path(store, Settings.from_env(), args.path)
        print(store.counts())
    elif args.cmd == "serve":
        import uvicorn

        uvicorn.run("invoice_extract.app:app", host="127.0.0.1", port=args.port)
    elif args.cmd == "export":
        from .app import store
        from .export import EXPORT_STATUSES, to_csv

        rows = [(r["id"], store.invoice(r), r["status"]) for s in EXPORT_STATUSES for r in store.list(s)]
        args.out.write_text(to_csv([r for r in rows if r[1]]), "utf-8")
        print(f"wrote {len(rows)} invoices to {args.out}")
    elif args.cmd == "ping":
        from .providers import Settings, complete

        s = Settings.from_env()
        r = complete(s, "Reply with one word.", "Say ok.")
        print(f"{s.provider} {s.base_url} {s.model}: {r.text.strip()!r} ({r.input_tokens}/{r.output_tokens} tokens)")


if __name__ == "__main__":
    main()
