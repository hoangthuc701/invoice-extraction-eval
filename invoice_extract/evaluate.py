"""Run the pipeline over a labelled split and write a report.

Model replies are cached under runs/<model>/<prompt version>/<doc>.json, so
validation rules and scoring can change without paying for new calls.
Validation runs at scoring time on the cached raw extraction.
"""
from __future__ import annotations

import json
import re
import statistics
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from .extract import PROMPT_VERSION, extract
from .providers import Settings
from .schema import ExtractionRun
from .scoring import DocScore, score_doc, summarize_by_kind
from .validate import validate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9.-]+", "_", text)


def run_dir(model: str) -> Path:
    return ROOT / "runs" / _slug(model) / PROMPT_VERSION


def load_split(split: str) -> list[dict]:
    ids = json.loads((DATA / "splits.json").read_text("utf-8"))[split]
    return [json.loads((DATA / "labels" / f"{i}.json").read_text("utf-8")) for i in ids]


def get_runs(labels: list[dict], settings: Settings, rerun: bool, workers: int) -> list[ExtractionRun]:
    out_dir = run_dir(settings.model)
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(label: dict) -> ExtractionRun:
        cache = out_dir / f"{label['doc_id']}.json"
        if cache.exists() and not rerun:
            cached = ExtractionRun.model_validate_json(cache.read_text("utf-8"))
            if cached.error is None:
                return cached
        run = extract(DATA / "docs" / label["file"], settings, label["doc_id"])
        cache.write_text(run.model_dump_json(indent=1), "utf-8")
        status = f"ERROR {run.error}" if run.error else f"{run.latency_s}s"
        print(f"  {label['doc_id']}: {status}", flush=True)
        return run

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(one, labels))


def _table(rows: dict[str, dict], keys: list[str]) -> str:
    cols = list(rows)
    lines = ["| metric | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for k in keys:
        lines.append(f"| {k} | " + " | ".join(str(rows[c].get(k, "")) for c in cols) + " |")
    return "\n".join(lines)


def report(split: str, settings: Settings, runs: list[ExtractionRun], scores: list[DocScore]) -> str:
    by_kind = summarize_by_kind(scores)
    ok_runs = [r for r in runs if r.error is None]
    lat = [r.latency_s for r in ok_runs]
    tin = sum(r.input_tokens for r in runs)
    tout = sum(r.output_tokens for r in runs)
    cost = settings.cost(tin, tout)
    cost_txt = f"${cost / len(runs):.4f}" if cost is not None else "n/a (set LLM_PRICE_*_PER_M)"
    head = [
        f"# Eval: split `{split}`, model `{settings.model}`, prompt `{PROMPT_VERSION}`",
        f"Run {date.today().isoformat()}. {len(runs)} documents "
        f"({sum(s.kind == 'degraded' for s in scores)} degraded).",
        "",
        _table(by_kind, ["documents", "failed_runs", "field_accuracy", "docs_fully_correct", "straight_through",
                         "escaped_errors", "wrong_docs_caught", "flag_recall", "flag_precision",
                         "critical_field_accuracy", "critical_escaped_errors",
                         "straight_through (policy critical)", "critical_escaped_errors (policy critical)",
                         "text_errors_auto_approved (policy critical)"]),
        "",
        "## Cost and speed",
        f"- tokens in/out per doc: {tin // len(runs)} / {tout // len(runs)}",
        f"- cost per doc: {cost_txt}",
        f"- latency p50 / max: {statistics.median(lat):.1f}s / {max(lat):.1f}s" if lat else "- latency: n/a",
        "",
        "## Accuracy per field",
        _table({k: v["per_field"] for k, v in by_kind.items()}, list(by_kind["all"]["per_field"])),
        "",
        "## Wrong values (gold vs read)",
    ]
    for s in scores:
        for path, gold, pred in s.wrong_details:
            mark = "flagged" if s.flagged.get(path) else "NOT flagged"
            head.append(f"- {s.doc_id} ({s.kind}) `{path}`: `{gold}` vs `{pred}` ({mark})")
    for r in runs:
        if r.error:
            head.append(f"- {r.doc_id}: run failed: {r.error}")
    return "\n".join(head) + "\n"


def evaluate(split: str, rerun: bool = False, workers: int = 4, limit: int | None = None) -> Path:
    settings = Settings.from_env()
    if not settings.api_key or not settings.model:
        raise SystemExit("Set LLM_API_KEY and LLM_MODEL in .env first (see .env.example)")
    labels = load_split(split)[:limit]
    print(f"{split}: {len(labels)} docs with {settings.model}")
    runs = get_runs(labels, settings, rerun, workers)
    scores = []
    for label, run in zip(labels, runs):
        scored = run.model_copy(deep=True)
        if scored.invoice:
            # country stands in for the per-client deployment setting (labels from katanaml have none)
            validate(scored.invoice, country=label.get("country"))
        scores.append(score_doc(label, scored))
    text = report(split, settings, runs, scores)
    out = ROOT / "reports" / f"eval-{split}-{_slug(settings.model)}-{PROMPT_VERSION}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, "utf-8")
    return out
