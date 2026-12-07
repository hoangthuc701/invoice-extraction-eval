"""Document -> Invoice: one model call, tolerant JSON parsing, one repair retry."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .documents import Prepared, prepare
from .providers import Settings, complete
from .schema import HEADER_FIELDS, ITEM_FIELDS, TOTAL_FIELDS, ExtractedField, ExtractionRun, Invoice, LineItem

PROMPT_VERSION = "v2"

SYSTEM = (
    "You read invoices and return their contents as JSON. You copy what is printed, "
    "character by character; you never compute, correct or guess a value, and you never "
    "replace an unfamiliar word or code with a familiar one."
)

FIELD_NOTES = """Fields:
- invoice_no, invoice_date: as printed.
- seller, client: name followed by full address, as one string.
- seller_tax_id, client_tax_id, iban: as printed, or null if absent.
- items: one entry per line-item row, in order. description, qty, net_price (unit price
  before tax), net_worth (line total before tax), vat_rate (e.g. "10%"), gross_worth
  (line total after tax).
- total_net, total_vat, total_gross: from the totals/summary section.

Every field is an object {"v": <string exactly as printed, or null>, "c": "high"|"medium"|"low"}.
Copy numbers exactly as printed, including currency signs, spaces and decimal commas.
Product codes, model numbers, brand and place names are often not dictionary words
(e.g. "Quorvella", "TX-B07l"): copy the printed letters, do not fix spelling.
Confidence is about whether every character is certain:
- high: every character is sharp; you could not read any of them another way.
- medium: every character is certain, but there is doubt about layout (which column,
  where a line item ends).
- low: at least one character could be read two ways (O/0/D/Q, B/8, I/l/1, S/5, rn/m,
  e/c, a/o), or part of the text is blurred and you filled it in.
When the image is blurry, check each character of codes, names and descriptions and use
low whenever one is in doubt. A wrong "high" is far more costly than a needless "low".
Return null with "c":"high" only when you are sure the field is not on the document."""


def _skeleton() -> str:
    f = {"v": "...", "c": "high"}
    shape = {name: f for name in HEADER_FIELDS}
    shape["items"] = [{name: f for name in ITEM_FIELDS}]
    shape.update({name: f for name in TOTAL_FIELDS})
    return json.dumps(shape)


def build_prompt(prepared: Prepared) -> str:
    source = (
        f"The invoice text, extracted from a digital PDF:\n<document>\n{prepared.text}\n</document>\n\n"
        if prepared.route == "text-layer"
        else "The invoice is in the attached image(s).\n\n"
    )
    return f"{source}{FIELD_NOTES}\n\nReturn only one JSON object of this shape, no prose:\n{_skeleton()}"


def parse_json(text: str) -> dict:
    """Pull the first JSON object out of a reply that may have fences or prose around it."""
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in reply")
    return json.loads(text[start : end + 1])


def _field(raw) -> ExtractedField:
    if isinstance(raw, dict):
        value = raw.get("v", raw.get("value"))
        conf = str(raw.get("c", raw.get("confidence", "low"))).lower()
    else:  # model returned a bare value
        value, conf = raw, "medium"
    if conf not in ("high", "medium", "low"):
        conf = "low"
    value = None if value is None or str(value).strip() in ("", "null", "None") else str(value).strip()
    return ExtractedField(value=value, confidence=conf)


def to_invoice(data: dict) -> Invoice:
    inv = Invoice(**{name: _field(data.get(name)) for name in HEADER_FIELDS + TOTAL_FIELDS})
    for row in data.get("items") or []:
        if isinstance(row, dict):
            inv.items.append(LineItem(**{name: _field(row.get(name)) for name in ITEM_FIELDS}))
    return inv


def extract(path: Path, settings: Settings, doc_id: str | None = None) -> ExtractionRun:
    """Run the model on one file. Never raises for model/parse problems: the run records the error."""
    doc_id = doc_id or path.stem
    run = ExtractionRun(doc_id=doc_id, model=settings.model, invoice=None)
    t0 = time.perf_counter()
    try:
        prepared = prepare(path)
        run.route = prepared.route
        reply = complete(settings, SYSTEM, build_prompt(prepared), prepared.images)
        run.input_tokens, run.output_tokens = reply.input_tokens, reply.output_tokens
        try:
            data = parse_json(reply.text)
        except ValueError:  # json.JSONDecodeError is a ValueError
            fix = complete(
                settings, SYSTEM,
                "This should be one valid JSON object but does not parse. Return it fixed, JSON only:\n"
                + reply.text[:12000],
            )
            run.input_tokens += fix.input_tokens
            run.output_tokens += fix.output_tokens
            data = parse_json(fix.text)
        run.invoice = to_invoice(data)
    except Exception as e:  # recorded, counted as a failed document in eval
        run.error = f"{type(e).__name__}: {e}"[:500]
    run.latency_s = round(time.perf_counter() - t0, 2)
    return run
