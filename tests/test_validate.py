from conftest import invoice_from_label

from invoice_extract.validate import validate


def test_correct_invoice_passes(sample_label):
    inv = validate(invoice_from_label(sample_label))
    assert inv.flagged_paths() == []
    assert not inv.needs_review


def test_misread_digit_is_caught(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].net_price.value = "444,80"  # 6 read as 8
    validate(inv)
    assert "items.0.net_price" in inv.flagged_paths()


def test_wrong_total_is_caught(sample_label):
    inv = invoice_from_label(sample_label)
    inv.total_net.value = "$ 889,20"  # model copied the first line instead of the total
    validate(inv)
    assert "total_net" in inv.flagged_paths()
    assert inv.doc_flags


def test_missing_required_and_low_confidence(sample_label):
    inv = invoice_from_label(sample_label)
    inv.invoice_no.value = None
    inv.client.confidence = "low"
    validate(inv)
    assert {"invoice_no", "client"} <= set(inv.flagged_paths())


def test_no_items_is_a_document_flag(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items = []
    validate(inv)
    assert inv.needs_review


def test_bad_iban(sample_label):
    inv = invoice_from_label(sample_label)
    inv.iban.value = "GB82WEST12345698765433"
    validate(inv)
    assert inv.flagged_paths() == ["iban"]


def test_real_labels_pass_every_rule(labels):
    """Every label in the eval set must pass all rules, IBAN checksum included, or the rules
    (or labels) are wrong. The upstream labels had IBANs misread by OCR (O/0, S/5, I/1);
    the printed IBANs are all valid, so a failing checksum means a bad label.
    """
    problems = []
    # partial labels from other annotators (items: null) are kept as annotated, errors included
    for label in (lb for lb in labels if lb["items"] is not None):
        inv = validate(invoice_from_label(label))
        bad = inv.flagged_paths()
        if bad or inv.doc_flags:
            problems.append((label["doc_id"], bad, inv.doc_flags))
    assert problems == []


def test_low_confidence_cleared_when_independent_checks_pass(sample_label):
    inv = invoice_from_label(sample_label, confidence="low")
    validate(inv)
    flagged = set(inv.flagged_paths())
    # amounts balance and the IBAN checksum holds, so the model's doubt is overruled
    assert not any(p.rsplit(".", 1)[-1] in {"qty", "net_price", "net_worth", "gross_worth", "vat_rate"} for p in flagged)
    assert not {"total_net", "total_vat", "total_gross", "iban"} & flagged
    # nothing can check these, so the doubt stands
    assert {"invoice_no", "invoice_date", "seller", "client", "items.0.description"} <= flagged


def test_low_confidence_number_still_flagged_when_equation_breaks(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].net_price.value = "1,00"
    inv.items[0].net_price.confidence = "low"
    validate(inv)
    assert "items.0.net_price" in inv.flagged_paths()


def test_critical_policy_highlights_doubtful_text_without_holding(sample_label):
    inv = invoice_from_label(sample_label)
    inv.items[0].description.confidence = "low"
    validate(inv)
    assert "items.0.description" in inv.flagged_paths()  # still highlighted for a reviewer
    assert inv.held_for_review("all")
    assert not inv.held_for_review("critical")


def test_critical_policy_still_holds_failed_rules_and_doubtful_ids(sample_label):
    inv = invoice_from_label(sample_label)
    inv.seller.value = None  # required field missing: a rule, not model doubt
    validate(inv)
    assert inv.held_for_review("critical")
    inv = invoice_from_label(sample_label)
    inv.invoice_no.confidence = "low"  # critical field, nothing can check it
    validate(inv)
    assert inv.held_for_review("critical")


def test_country_rules_check_tax_ids_and_dayfirst_dates(sample_label):
    inv = invoice_from_label(sample_label)
    inv.invoice_date.value = "20-06-2019 14:50"
    inv.seller_tax_id.value = "508870526"
    inv.seller_tax_id.confidence = "low"
    inv.client_tax_id.value = "510776314"  # misread of 510776914
    validate(inv, country="PT")
    flagged = set(inv.flagged_paths())
    assert "client_tax_id" in flagged
    assert not {"invoice_date", "seller_tax_id"} & flagged  # checksum holds, doubt cleared


def test_country_flags_empty_expected_fields(sample_label):
    inv = invoice_from_label(sample_label)
    inv.seller_tax_id.value = "508870526"
    inv.client_tax_id.value = None  # faint print, model gave null with high confidence
    inv.total_vat.value = None
    validate(inv, country="PT")
    assert {"client_tax_id", "total_vat"} <= set(inv.flagged_paths())
    assert inv.held_for_review("critical")


def _retail_receipt(sample_label, line_amount="24.25"):
    """One line printed with VAT included, VAT shown only in the summary (19.72 + 4.53)."""
    inv = invoice_from_label(sample_label)
    inv.items = inv.items[:1]
    it = inv.items[0]
    it.qty.value, it.net_price.value, it.vat_rate.value = "1", "24.25", "23%"
    it.net_worth.value = it.gross_worth.value = line_amount
    inv.total_net.value, inv.total_vat.value, inv.total_gross.value = "19.72", "4.53", "24.25"
    return inv


def test_vat_inclusive_receipt_lines_pass(sample_label):
    inv = validate(_retail_receipt(sample_label))
    assert inv.flagged_paths() == [] and not inv.doc_flags


def test_misread_line_on_vat_inclusive_receipt_is_caught(sample_label):
    inv = validate(_retail_receipt(sample_label, line_amount="21.25"))
    assert inv.doc_flags  # neither the net nor the gross total matches the lines


def test_pt_nib_checked_like_an_iban(sample_label):
    inv = invoice_from_label(sample_label)
    inv.iban.value = "0033 0000 01280286463 52"  # PT receipts print the NIB, not the IBAN
    validate(inv, country="PT")
    assert "iban" not in inv.flagged_paths()
    inv = invoice_from_label(sample_label)
    inv.iban.value = "0033 0000 01280286463 53"  # one digit off
    validate(inv, country="PT")
    assert "iban" in inv.flagged_paths()
    inv = invoice_from_label(sample_label)
    inv.iban.value = "0033 0000 01280286463 52"
    validate(inv)  # without a country there is no national format to fall back on
    assert "iban" in inv.flagged_paths()


def test_no_country_means_no_tax_id_checksum(sample_label):
    inv = invoice_from_label(sample_label)  # katanaml tax IDs are not PT NIFs
    validate(inv)
    assert not {"seller_tax_id", "client_tax_id"} & set(inv.flagged_paths())
