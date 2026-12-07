"""Send approved invoices onward: CSV for spreadsheets/accounting import, webhook for systems.

Values are exported normalised (ISO dates, plain decimals) so the receiving system
does not have to parse "$ 1 234,56".
"""
from __future__ import annotations

import csv
import io
import os

import httpx

from .normalize import canonical
from .schema import HEADER_FIELDS, ITEM_FIELDS, TOTAL_FIELDS, Invoice

EXPORT_STATUSES = ("approved", "auto_approved")


def _c(name: str, value: str | None) -> str:
    v = canonical(name, value) if name in {"invoice_date", *TOTAL_FIELDS, *ITEM_FIELDS} - {"description"} else value
    return "" if v is None else str(v)


def invoice_payload(doc_id: int, inv: Invoice, status: str) -> dict:
    return {
        "document_id": doc_id,
        "status": status,
        **{name: _c(name, getattr(inv, name).value) for name in HEADER_FIELDS + TOTAL_FIELDS},
        "items": [{name: _c(name, getattr(it, name).value) for name in ITEM_FIELDS} for it in inv.items],
    }


def to_csv(rows: list[tuple[int, Invoice, str]]) -> str:
    """One CSV line per line item; header fields repeat on each line."""
    buf = io.StringIO()
    cols = ["document_id", "status", *HEADER_FIELDS, *TOTAL_FIELDS, "line_no", *(f"item_{n}" for n in ITEM_FIELDS)]
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    for doc_id, inv, status in rows:
        p = invoice_payload(doc_id, inv, status)
        base = {k: v for k, v in p.items() if k != "items"}
        for n, item in enumerate(p["items"] or [{}], start=1):
            w.writerow({**base, "line_no": n if item else "", **{f"item_{k}": v for k, v in item.items()}})
    return buf.getvalue()


def send_webhook(payload: dict) -> str:
    """POST the invoice to WEBHOOK_URL if configured. Returns a short status for the UI."""
    url = os.getenv("WEBHOOK_URL", "").strip()
    if not url:
        return "no webhook configured"
    try:
        r = httpx.post(url, json=payload, timeout=10)
        return f"webhook HTTP {r.status_code}"
    except httpx.HTTPError as e:
        return f"webhook failed: {type(e).__name__}"
