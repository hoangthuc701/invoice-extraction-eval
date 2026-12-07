import csv
import io
from email.message import EmailMessage

import pymupdf
from conftest import invoice_from_label

from invoice_extract.documents import prepare_bytes
from invoice_extract.export import to_csv
from invoice_extract.intake import iter_inputs
from invoice_extract.schema import ExtractionRun
from invoice_extract.store import Store


def _pdf(text: str | None) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    return doc.tobytes()


def test_email_attachments_are_found(tmp_path):
    msg = EmailMessage()
    msg["Subject"] = "Invoice"
    msg.set_content("see attached")
    msg.add_attachment(_pdf("x"), maintype="application", subtype="pdf", filename="inv-1.pdf")
    msg.add_attachment(b"hello", maintype="text", subtype="plain", filename="notes.txt")
    (tmp_path / "mail.eml").write_bytes(msg.as_bytes())
    found = list(iter_inputs(tmp_path))
    assert [(s, n) for s, n, _ in found] == [("email:mail.eml", "inv-1.pdf")]


def test_routing_text_layer_vs_vision():
    digital = prepare_bytes(_pdf("INVOICE no 42 " * 10), ".pdf")
    assert digital.route == "text-layer" and "INVOICE no 42" in digital.text
    scanned = prepare_bytes(_pdf(None), ".pdf")
    assert scanned.route == "vision" and len(scanned.images) == 1


def test_duplicate_detection(tmp_path, sample_label):
    store = Store(tmp_path / "t.db")
    first = store.add("a", tmp_path / "a.pdf", "a.pdf", "file:a", ExtractionRun(
        doc_id="a", model="m", invoice=invoice_from_label(sample_label)))
    second_inv = invoice_from_label(sample_label)
    second_inv.seller.value = "BRADLEY-ANDRADE, 9879 Elizabeth Common"  # same seller, other formatting
    store.add("b", tmp_path / "b.pdf", "b.pdf", "email:x", ExtractionRun(doc_id="b", model="m", invoice=second_inv))
    row = store.get(2)
    assert row["status"] == "needs_review"
    assert f"#{first}" in store.invoice(row).doc_flags[0]


def test_csv_has_one_line_per_item(sample_label):
    text = to_csv([(1, invoice_from_label(sample_label), "approved")])
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 2
    assert rows[0]["invoice_date"] == "2015-09-18"
    assert rows[0]["total_gross"] == "989.12"
    assert rows[1]["item_net_worth"] == "10.00"
