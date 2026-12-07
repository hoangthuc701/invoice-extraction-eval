from conftest import invoice_from_label

from invoice_extract.schema import ExtractionRun
from invoice_extract.scoring import score_doc, summarize
from invoice_extract.validate import validate


def _run(inv):
    return ExtractionRun(doc_id="t-1", model="m", invoice=validate(inv) if inv else None)


def test_perfect_read(sample_label):
    s = score_doc(sample_label, _run(invoice_from_label(sample_label)))
    assert s.correct and not s.needs_review
    summary = summarize([s])
    assert summary["field_accuracy"] == "100.0%"
    assert summary["straight_through"] == "100.0%"


def test_formatting_differences_are_not_errors(sample_label):
    inv = invoice_from_label(sample_label)
    inv.total_gross.value = "989.12"
    inv.invoice_date.value = "2015-09-18"
    assert score_doc(sample_label, _run(inv)).correct


def test_caught_error(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].net_price.value = "444,80"
    s = score_doc(sample_label, _run(inv))
    assert not s.correct and s.needs_review
    summary = summarize([s])
    assert summary["wrong_docs_caught"] == "100.0%"
    assert summary["escaped_errors"].startswith("0 of 0")


def test_escaped_error(sample_label):
    # Wrong client name: no arithmetic can catch it, confidence high -> escapes review.
    inv = invoice_from_label(sample_label)
    inv.client.value = "Castro LLC"
    s = score_doc(sample_label, _run(inv))
    assert not s.correct and not s.needs_review
    assert summarize([s])["escaped_errors"].startswith("1 of 1")


def test_missing_item_and_failed_run(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items = inv.items[:1]
    s = score_doc(sample_label, _run(inv))
    assert not s.item_count_ok and not s.correct
    failed = score_doc(sample_label, _run(None))
    assert not failed.ok and failed.needs_review
    assert summarize([failed])["failed_runs"] == 1


def test_description_typo_is_not_a_critical_error(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].description.value = "Totally different text"
    s = score_doc(sample_label, _run(inv))
    assert not s.correct
    assert s.critical_correct
    assert summarize([s])["critical_field_accuracy"] == "100.0%"


def test_wrong_amount_is_a_critical_error(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].net_worth.value = "1,00"
    s = score_doc(sample_label, _run(inv))
    assert not s.critical_correct


def test_partial_label_scores_only_annotated_fields(sample_label):
    # Third-party annotations label a few header fields and no line items.
    label = {**sample_label, "items": None, "date_order": "dmy",
             "scored_fields": ["invoice_no", "invoice_date", "total_gross"],
             "header": {**sample_label["header"], "invoice_date": "2015-12-09"}}
    inv = invoice_from_label(sample_label)
    inv.invoice_date.value = "09/12/2015"  # printed day-first
    inv.client.value = "anything"  # not annotated, so not scored
    s = score_doc(label, _run(inv))
    assert set(s.fields) == {"invoice_no", "invoice_date", "total_gross"}
    assert s.correct
