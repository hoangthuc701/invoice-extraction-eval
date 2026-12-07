from invoice_extract.extract import build_prompt, parse_json, to_invoice
from invoice_extract.documents import Prepared


def test_parse_json_with_fences_and_prose():
    reply = 'Here you go:\n```json\n{"invoice_no": {"v": "123", "c": "high"}}\n```\nDone.'
    assert parse_json(reply) == {"invoice_no": {"v": "123", "c": "high"}}


def test_to_invoice_tolerates_shapes():
    inv = to_invoice({
        "invoice_no": {"v": "123", "c": "HIGH"},
        "invoice_date": "09/18/2015",          # bare value
        "seller": {"v": "null", "c": "high"},  # string "null" means absent
        "iban": {"v": "GB1", "c": "unsure"},   # unknown confidence -> low
        "items": [{"description": {"v": "A", "c": "high"}, "qty": {"v": "1,00", "c": "medium"}}, "junk"],
    })
    assert inv.invoice_no.value == "123" and inv.invoice_no.confidence == "high"
    assert inv.invoice_date.value == "09/18/2015" and inv.invoice_date.confidence == "medium"
    assert inv.seller.value is None
    assert inv.iban.confidence == "low"
    assert len(inv.items) == 1 and inv.items[0].qty.value == "1,00"
    assert inv.items[0].net_price.value is None


def test_prompt_routes():
    assert "<document>" in build_prompt(Prepared("text-layer", text="INVOICE 1"))
    assert "attached image" in build_prompt(Prepared("vision"))
