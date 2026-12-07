"""Business-rule checks that decide which fields a human must look at.

A model's own confidence is not enough: models are often confidently wrong.
The arithmetic on an invoice is redundant (qty x price = net, net + VAT = gross,
items sum to the total), so a misread digit usually breaks at least one equation.
Every failed rule flags the fields involved; a document with no flags goes
straight through.

The same redundancy also clears doubt: a field the model marked low-confidence is not
flagged if it took part in a check that passed (an equation that balances, an IBAN
whose checksum holds, a tax ID whose check digit holds). A misread digit almost never
keeps every equation balanced, so a passing check is stronger evidence than the model's
own opinion. Fields with no independent check (invoice number, date, names, descriptions,
tax IDs when no country checksum is set) keep the flag.
"""
from __future__ import annotations

import os
from decimal import Decimal

from .normalize import iban_valid, number_readings, parse_date, parse_number, parse_percent, pt_nif_valid
from .schema import REQUIRED_FIELDS, ExtractedField, Invoice

TOLERANCE = Decimal("0.02")  # one cent of rounding on each side
# Country of the documents, set per deployment (one client = one country). It decides how
# dates are read and which tax-ID checksum applies. None = no country rules.
DAYFIRST_COUNTRIES = {"PT"}
TAX_ID_CHECKS = {"PT": pt_nif_valid}
# Fields every document of that country carries, so an empty one means the model missed it
# (models return null with high confidence for faint print). PT invoices print the seller NIF
# and the VAT amount by law; the buyer NIF is what makes a purchase deductible, so a
# purchase-side deployment wants a person to look when it is absent, printed or not.
EXPECTED_FIELDS = {"PT": ["seller_tax_id", "client_tax_id", "total_vat"]}
# Domestic account numbers printed instead of an IBAN: (IBAN prefix, digits). A PT NIB is the
# IBAN without "PT50" and shares its mod-97 check, so the prefix makes it checkable.
NATIONAL_ACCOUNTS = {"PT": ("PT50", 21)}


def deployment_country() -> str | None:
    """Country of this deployment's documents, from INVOICE_COUNTRY (e.g. "PT"); unset = none.
    The app and intake use it; the eval takes the country from each label instead."""
    return os.getenv("INVOICE_COUNTRY", "").strip().upper() or None


def _account_valid(value: str, country: str | None) -> bool:
    if iban_valid(value):
        return True
    prefix, digits = NATIONAL_ACCOUNTS.get(country, (None, None))
    code = "".join(ch for ch in value if ch.isdigit())
    return prefix is not None and len(code) == digits and code == "".join(value.split()) and iban_valid(prefix + code)


def _flag(field: ExtractedField, reason: str) -> None:
    if reason not in field.flags:
        field.flags.append(reason)


def _num(field: ExtractedField) -> Decimal | None:
    return parse_number(field.value)


def _close(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) <= TOLERANCE


def check_presence_and_format(inv: Invoice, verified: set[int], country: str | None = None) -> None:
    for name in REQUIRED_FIELDS:
        f = getattr(inv, name)
        if not f.value:
            _flag(f, "required field missing")
    for name in EXPECTED_FIELDS.get(country, []):
        f = getattr(inv, name)
        if not f.value:
            _flag(f, f"{country} documents carry this field, none read")
    if inv.invoice_date.value and parse_date(inv.invoice_date.value, country in DAYFIRST_COUNTRIES) is None:
        _flag(inv.invoice_date, "date not understood")
    if inv.iban.value:
        if _account_valid(inv.iban.value, country):
            verified.add(id(inv.iban))
        else:
            _flag(inv.iban, "IBAN checksum fails")
    tax_id_ok = TAX_ID_CHECKS.get(country)
    for f in (inv.seller_tax_id, inv.client_tax_id) if tax_id_ok else ():
        if f.value:
            if tax_id_ok(f.value):
                verified.add(id(f))
            else:
                _flag(f, f"{country} tax ID checksum fails")
    for path, f in inv.all_fields():
        bare = path.rsplit(".", 1)[-1]
        if f.value and bare in {"qty", "net_price", "net_worth", "gross_worth", "total_net", "total_vat", "total_gross"}:
            if parse_number(f.value) is None:
                _flag(f, "not a number")


def check_line_items(inv: Invoice, verified: set[int]) -> None:
    if not inv.items:
        inv.doc_flags.append("no line items found")
        return
    for item in inv.items:
        qty, price, net, gross = _num(item.qty), _num(item.net_price), _num(item.net_worth), _num(item.gross_worth)
        rate = parse_percent(item.vat_rate.value)
        if None not in (qty, price, net):
            group = (item.qty, item.net_price, item.net_worth)
            # quantities and unit prices may carry 3 decimals ("31.20 L x 1.424"), so try each reading
            products = [q * p for q in number_readings(item.qty.value) for p in number_readings(item.net_price.value)]
            if any(_close(x, net) for x in products):
                verified.update(id(f) for f in group)
            elif gross is not None and any(_close(x, gross) for x in products):
                # retail receipts print the unit price with VAT included
                verified.update(id(f) for f in (item.qty, item.net_price, item.gross_worth))
            else:
                for f in group:
                    _flag(f, "qty x price != net worth")
        if None not in (net, gross) and _close(net, gross):
            # the receipt prints one VAT-inclusive amount per line and the VAT only in the
            # summary; nothing to check on the line, check_totals sums these against the gross
            continue
        if None not in (net, rate, gross):
            group = (item.net_worth, item.vat_rate, item.gross_worth)
            if _close(net * (1 + rate / 100), gross):
                verified.update(id(f) for f in group)
            else:
                for f in group:
                    _flag(f, "net worth + VAT != gross worth")


def check_totals(inv: Invoice, verified: set[int]) -> None:
    net, vat, gross = _num(inv.total_net), _num(inv.total_vat), _num(inv.total_gross)
    item_nets = [_num(i.net_worth) for i in inv.items]
    item_grosses = [_num(i.gross_worth) for i in inv.items]
    if inv.items and net is not None and None not in item_nets:
        if _close(sum(item_nets), net):
            verified.add(id(inv.total_net))
        elif (gross is not None and None not in item_grosses
              and all(_close(n, g) for n, g in zip(item_nets, item_grosses))
              and _close(sum(item_grosses), gross)):
            # every line is one VAT-inclusive amount (retail receipt): they add up to the gross
            # total instead. Only then: on an invoice with net lines a wrong total net must stay caught.
            verified.add(id(inv.total_gross))
            verified.update(id(f) for i in inv.items for f in (i.net_worth, i.gross_worth))
        else:
            _flag(inv.total_net, "line items do not add up to total net")
            inv.doc_flags.append(f"items sum to {sum(item_nets)}, total net says {net}")
    if None not in (net, vat, gross):
        group = (inv.total_net, inv.total_vat, inv.total_gross)
        if _close(net + vat, gross):
            verified.update(id(f) for f in group)
        else:
            for f in group:
                _flag(f, "net + VAT != gross")


def check_confidence(inv: Invoice, flag_confidence: set[str], verified: set[int]) -> None:
    """Flag doubtful fields the model reported, unless an independent check already passed."""
    for _, f in inv.all_fields():
        if f.value and f.confidence in flag_confidence and id(f) not in verified:
            _flag(f, f"model confidence {f.confidence}")


def validate(inv: Invoice, flag_confidence: set[str] | None = None, country: str | None = None) -> Invoice:
    """Run every rule in place and return the same invoice.

    `flag_confidence` lists the model confidence levels that force review;
    default {"low"}. `country` (e.g. "PT") turns on that country's date order,
    tax-ID checksum and expected fields.
    """
    flag_confidence = {"low"} if flag_confidence is None else flag_confidence
    verified: set[int] = set()  # id() of fields that passed an independent check
    check_presence_and_format(inv, verified, country)
    check_line_items(inv, verified)
    check_totals(inv, verified)
    check_confidence(inv, flag_confidence, verified)
    return inv
