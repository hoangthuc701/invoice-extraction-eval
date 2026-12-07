import importlib

import pytest
from conftest import invoice_from_label
from fastapi.testclient import TestClient
from PIL import Image

from invoice_extract.schema import ITEM_FIELDS, ExtractionRun
from invoice_extract.validate import validate


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB", str(tmp_path / "app.db"))
    monkeypatch.delenv("WEBHOOK_URL", raising=False)
    import invoice_extract.app as app_module

    app_module = importlib.reload(app_module)
    return TestClient(app_module.app), app_module.store, tmp_path


def _add(store, tmp_path, inv, name="a"):
    img = tmp_path / f"{name}.png"
    Image.new("RGB", (40, 60), "white").save(img)
    return store.add(name, img, f"{name}.png", "file:test", ExtractionRun(doc_id=name, model="m", invoice=validate(inv)))


def test_queue_review_fix_and_export(client, sample_label):
    http, store, tmp_path = client
    inv = invoice_from_label(sample_label)
    inv.items[0].net_price.value = "444,80"  # misread
    doc = _add(store, tmp_path, inv)
    assert store.get(doc)["status"] == "needs_review"

    page = http.get(f"/doc/{doc}")
    assert page.status_code == 200 and "qty x price" in page.text
    assert http.get(f"/doc/{doc}/image").headers["content-type"] == "image/png"

    form = {n: getattr(inv, n).value or "" for n in inv.scalar_fields()}
    for i, item in enumerate(inv.items):
        form.update({f"items.{i}.{n}": getattr(item, n).value or "" for n in ITEM_FIELDS})
    form.update({f"items.{len(inv.items)}.{n}": "" for n in ITEM_FIELDS})  # blank add-row

    still_wrong = http.post(f"/doc/{doc}", data=form)
    assert "Rules still fail" in still_wrong.text and store.get(doc)["status"] == "needs_review"

    form["items.0.net_price"] = "444,60"
    done = http.post(f"/doc/{doc}", data=form, follow_redirects=False)
    assert done.status_code == 303 and store.get(doc)["status"] == "approved"
    assert len(store.invoice(store.get(doc)).items) == 2  # blank row dropped

    csv_text = http.get("/export.csv").text
    assert "444.60" in csv_text and csv_text.count("\n") == 3  # header + 2 items
