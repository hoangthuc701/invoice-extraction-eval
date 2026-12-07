"""Review queue: a reviewer sees the page next to the extracted fields, with
flagged fields highlighted, fixes what is wrong and approves.

Run: uvicorn invoice_extract.app:app --reload   (or: python -m invoice_extract serve)
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlencode

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from .documents import SUPPORTED_SUFFIXES, preview_png
from .export import EXPORT_STATUSES, invoice_payload, send_webhook, to_csv
from .intake import VAR, ingest_bytes
from .providers import Settings
from .schema import HEADER_FIELDS, ITEM_FIELDS, TOTAL_FIELDS, ExtractedField, Invoice, LineItem
from .store import Store
from .validate import deployment_country, validate

app = FastAPI(title="Invoice review")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
store = Store(Path(os.getenv("APP_DB", VAR / "invoices.db")))
LABELS = {
    "invoice_no": "Invoice no.", "invoice_date": "Date", "seller": "Seller", "client": "Client",
    "seller_tax_id": "Seller tax ID", "client_tax_id": "Client tax ID", "iban": "IBAN",
    "total_net": "Total net", "total_vat": "Total VAT", "total_gross": "Total gross",
    "description": "Description", "qty": "Qty", "net_price": "Unit price", "net_worth": "Net",
    "vat_rate": "VAT %", "gross_worth": "Gross",
}


def _row_or_404(doc_id: int):
    row = store.get(doc_id)
    if row is None:
        raise HTTPException(404, "no such document")
    return row


@app.get("/", response_class=HTMLResponse)
def index(request: Request, status: str | None = None):
    rows = store.list(status)
    return templates.TemplateResponse(request, "index.html", {
        "rows": rows, "counts": store.counts(), "status": status,
        "flag_counts": {r["id"]: len((store.invoice(r) or Invoice()).flagged_paths()) for r in rows},
    })


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if Path(file.filename or "").suffix.lower() not in SUPPORTED_SUFFIXES:
        raise HTTPException(400, f"supported: {', '.join(sorted(SUPPORTED_SUFFIXES))}")
    row_id, _ = ingest_bytes(store, Settings.from_env(), "upload", file.filename, await file.read())
    return RedirectResponse(f"/doc/{row_id}" if row_id else "/", status_code=303)


@app.get("/doc/{doc_id}/image")
def image(doc_id: int):
    return Response(preview_png(Path(_row_or_404(doc_id)["file_path"])), media_type="image/png")


def _render(request: Request, doc_id: int, inv: Invoice, message: str = ""):
    row = _row_or_404(doc_id)
    return templates.TemplateResponse(request, "review.html", {
        "row": row, "inv": inv, "run": store.run_info(row), "labels": LABELS, "message": message,
        "header_fields": HEADER_FIELDS, "total_fields": TOTAL_FIELDS, "item_fields": ITEM_FIELDS,
        "items": inv.items + [LineItem()],  # one blank row to add a missed line item
    })


@app.get("/doc/{doc_id}", response_class=HTMLResponse)
def review(request: Request, doc_id: int):
    return _render(request, doc_id, store.invoice(_row_or_404(doc_id)) or Invoice())


def _from_form(form, previous: Invoice) -> Invoice:
    """Build the reviewed invoice. Unchanged values keep model confidence; edited ones become 'high'."""
    def field(name: str, old: ExtractedField) -> ExtractedField:
        value = (form.get(name) or "").strip() or None
        return ExtractedField(value=value, confidence=old.confidence if value == old.value else "high")

    inv = Invoice(**{n: field(n, getattr(previous, n)) for n in HEADER_FIELDS + TOTAL_FIELDS})
    i = 0
    while f"items.{i}.description" in form:
        old = previous.items[i] if i < len(previous.items) else LineItem()
        item = LineItem(**{n: field(f"items.{i}.{n}", getattr(old, n)) for n in ITEM_FIELDS})
        if any(getattr(item, n).value for n in ITEM_FIELDS):  # an all-blank row means "delete"
            inv.items.append(item)
        i += 1
    return inv


@app.post("/doc/{doc_id}", response_class=HTMLResponse)
async def save(request: Request, doc_id: int, force: str | None = Form(default=None)):
    row = _row_or_404(doc_id)
    inv = _from_form(await request.form(), store.invoice(row) or Invoice())
    validate(inv, flag_confidence=set(), country=deployment_country())  # the reviewer has seen every value; re-check the arithmetic only
    if inv.needs_review and not force:
        return _render(request, doc_id, inv, "Rules still fail on the highlighted fields. Fix them, "
                                             "or tick 'approve anyway' if the document itself is inconsistent.")
    store.approve(doc_id, inv)
    hook = send_webhook(invoice_payload(doc_id, inv, "approved"))
    nxt = next((r["id"] for r in store.list("needs_review") + store.list("failed")), None)
    note = urlencode({"saved": doc_id, "hook": hook})
    return RedirectResponse(f"/doc/{nxt}?{note}" if nxt else f"/?{note}", status_code=303)


@app.get("/export.csv")
def export_csv():
    rows = [(r["id"], store.invoice(r), r["status"]) for s in EXPORT_STATUSES for r in store.list(s)]
    return Response(to_csv([r for r in rows if r[1]]), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=invoices.csv"})
