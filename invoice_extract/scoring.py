"""Compare extractions to labels and compute the numbers a buyer asks about.

- field accuracy: share of labelled values read correctly (after normalisation)
- straight-through rate: documents with no flag, i.e. no human touch
- escaped errors: straight-through documents that are actually wrong (the costly case)
- catch rate: wrong documents that were sent to review
- flag precision/recall at field level
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from .normalize import same
from .schema import HEADER_FIELDS, ITEM_FIELDS, TOTAL_FIELDS, ExtractionRun, is_critical


@dataclass
class DocScore:
    doc_id: str
    kind: str
    ok: bool  # run produced an invoice
    fields: dict[str, bool] = field(default_factory=dict)  # path -> correct
    flagged: dict[str, bool] = field(default_factory=dict)  # path -> flagged
    item_count_ok: bool = True
    needs_review: bool = True  # held under REVIEW_POLICY=all
    held_critical_policy: bool = True  # held under REVIEW_POLICY=critical
    wrong_details: list[tuple[str, str | None, str | None]] = field(default_factory=list)

    @property
    def correct(self) -> bool:
        return self.ok and self.item_count_ok and all(self.fields.values())

    @property
    def critical_correct(self) -> bool:
        """Every field that moves money or identifies the invoice is right (free text ignored)."""
        return self.ok and self.item_count_ok and all(ok for p, ok in self.fields.items() if is_critical(p))



def score_doc(label: dict, run: ExtractionRun) -> DocScore:
    gold_scalars = {**label["header"], **label["totals"]}
    gold_items = label["items"]
    # Sources annotated by others label only some fields: score those, and skip line
    # items when the label has none (items: null), instead of counting them as wrong.
    scored = label.get("scored_fields") or HEADER_FIELDS + TOTAL_FIELDS
    dayfirst = label.get("date_order") == "dmy"
    ds = DocScore(label["doc_id"], label.get("kind", "clean"), ok=run.invoice is not None)
    inv = run.invoice
    for name in scored:
        gold = gold_scalars.get(name)
        pred_f = getattr(inv, name) if inv else None
        pred = pred_f.value if pred_f else None
        ds.fields[name] = inv is not None and same(name, pred, gold, dayfirst=dayfirst)
        ds.flagged[name] = bool(pred_f and pred_f.needs_review)
        if not ds.fields[name]:
            ds.wrong_details.append((name, gold, pred))
    if gold_items is None:
        ds.needs_review = inv is None or inv.held_for_review("all")
        ds.held_critical_policy = inv is None or inv.held_for_review("critical")
        return ds
    pred_items = inv.items if inv else []
    ds.item_count_ok = len(pred_items) == len(gold_items)
    for i in range(max(len(gold_items), len(pred_items))):
        g = gold_items[i] if i < len(gold_items) else {}
        p = pred_items[i] if i < len(pred_items) else None
        for name in ITEM_FIELDS:
            path = f"items.{i}.{name}"
            pf = getattr(p, name) if p else None
            pred = pf.value if pf else None
            ds.fields[path] = p is not None and i < len(gold_items) and same(name, pred, g.get(name))
            ds.flagged[path] = bool(pf and pf.needs_review)
            if not ds.fields[path]:
                ds.wrong_details.append((path, g.get(name), pred))
    ds.needs_review = inv is None or inv.held_for_review("all")
    ds.held_critical_policy = inv is None or inv.held_for_review("critical")
    return ds


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%" if d else "n/a"


def summarize(scores: list[DocScore]) -> dict:
    n = len(scores)
    st = [s for s in scores if not s.needs_review]
    wrong_docs = [s for s in scores if not s.correct]
    escaped = [s for s in st if not s.correct]
    caught = [s for s in wrong_docs if s.needs_review]
    wrong_fields = flagged_fields = flagged_wrong = 0
    per_field: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for s in scores:
        for path, ok in s.fields.items():
            key = "items." + path.rsplit(".", 1)[-1] if path.startswith("items.") else path
            per_field[key][0] += ok
            per_field[key][1] += 1
            flagged = s.flagged.get(path, False)
            wrong_fields += not ok
            flagged_fields += flagged
            flagged_wrong += flagged and not ok
    total_ok = sum(v[0] for v in per_field.values())
    total = sum(v[1] for v in per_field.values())
    crit = [v for k, v in per_field.items() if is_critical(k)]
    crit_escaped = [s for s in st if not s.critical_correct]
    st_c = [s for s in scores if not s.held_critical_policy]
    return {
        "documents": n,
        "failed_runs": sum(not s.ok for s in scores),
        "field_accuracy": _pct(total_ok, total),
        "docs_fully_correct": _pct(sum(s.correct for s in scores), n),
        "straight_through": _pct(len(st), n),
        "escaped_errors": f"{len(escaped)} of {len(st)} straight-through docs",
        "wrong_docs_caught": _pct(len(caught), len(wrong_docs)),
        "flag_recall": _pct(flagged_wrong, wrong_fields),
        "flag_precision": _pct(flagged_wrong, flagged_fields),
        "critical_field_accuracy": _pct(sum(v[0] for v in crit), sum(v[1] for v in crit)),
        "critical_escaped_errors": f"{len(crit_escaped)} of {len(st)} straight-through docs",
        "straight_through (policy critical)": _pct(len(st_c), n),
        "critical_escaped_errors (policy critical)":
            f"{sum(not s.critical_correct for s in st_c)} of {len(st_c)} straight-through docs",
        "text_errors_auto_approved (policy critical)": f"{sum(not s.correct for s in st_c)} docs",
        "per_field": {k: _pct(v[0], v[1]) for k, v in per_field.items()},
    }


def summarize_by_kind(scores: list[DocScore]) -> dict[str, dict]:
    out = {"all": summarize(scores)}
    for kind in sorted({s.kind for s in scores}):
        out[kind] = summarize([s for s in scores if s.kind == kind])
    return out
