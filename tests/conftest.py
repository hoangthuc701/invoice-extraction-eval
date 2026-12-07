import json
from pathlib import Path

import pytest

from invoice_extract.schema import HEADER_FIELDS, ITEM_FIELDS, TOTAL_FIELDS, ExtractedField, Invoice, LineItem

DATA = Path(__file__).resolve().parents[1] / "data"


def invoice_from_label(label: dict, confidence: str = "high") -> Invoice:
    """An extraction that matches the label exactly, as a perfect model would return it."""
    def f(v):
        return ExtractedField(value=v, confidence=confidence)

    scalars = {**label["header"], **label["totals"]}
    inv = Invoice(**{n: f(scalars.get(n)) for n in HEADER_FIELDS + TOTAL_FIELDS})
    inv.items = [LineItem(**{n: f(it.get(n)) for n in ITEM_FIELDS}) for it in label["items"]]
    return inv


@pytest.fixture(scope="session")
def labels() -> list[dict]:
    files = sorted((DATA / "labels").glob("*.json"))
    if not files:
        pytest.skip("run scripts/prepare_dataset.py first")
    return [json.loads(p.read_text("utf-8")) for p in files]


@pytest.fixture
def sample_label() -> dict:
    return {
        "doc_id": "t-1",
        "kind": "clean",
        "header": {"invoice_no": "97159829", "invoice_date": "09/18/2015",
                   "seller": "Bradley-Andrade 9879 Elizabeth Common", "client": "Castro PLC",
                   "seller_tax_id": "985-73-8194", "client_tax_id": "994-72-1270",
                   "iban": "GB82WEST12345698765432"},
        "items": [
            {"description": "Chess table", "qty": "2,00", "net_price": "444,60", "net_worth": "889,20",
             "vat_rate": "10%", "gross_worth": "978,12"},
            {"description": "Lamp", "qty": "1,00", "net_price": "10,00", "net_worth": "10,00",
             "vat_rate": "10%", "gross_worth": "11,00"},
        ],
        "totals": {"total_net": "$ 899,20", "total_vat": "$ 89,92", "total_gross": "$ 989,12"},
    }
