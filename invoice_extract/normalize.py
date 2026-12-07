"""Turn printed values into comparable ones.

Invoices print "$ 1 234,56", "1,234.56", "10%", "09/18/2015". Scoring and validation
both need one canonical form, otherwise a correct read counts as an error.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

MONEY_FIELDS = {"total_net", "total_vat", "total_gross", "net_price", "net_worth", "gross_worth"}
NUMBER_FIELDS = MONEY_FIELDS | {"qty"}
DATE_FIELDS = {"invoice_date"}
CODE_FIELDS = {"invoice_no", "seller_tax_id", "client_tax_id", "iban"}
PERCENT_FIELDS = {"vat_rate"}

_DATE_FORMATS = ["%m/%d/%Y", "%Y-%m-%d", "%d.%m.%Y", "%m-%d-%Y", "%d %B %Y", "%B %d, %Y"]


def parse_number(text: str | None) -> Decimal | None:
    """Parse '$ 1 234,56', '1,234.56', '889,20', '-5' into Decimal.

    The last '.' or ',' followed by 1-2 digits is the decimal mark; every other
    separator is a thousands separator.
    """
    if text is None:
        return None
    s = re.sub(r"[^\d,.\-]", "", str(text))
    if not s or not re.search(r"\d", s):
        return None
    m = re.search(r"[.,](\d{1,2})$", s)
    if m:
        whole = re.sub(r"[.,]", "", s[: m.start()])
        s = f"{whole}.{m.group(1)}"
    else:
        s = re.sub(r"[.,]", "", s)
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


_ONE_SEP_THREE_DIGITS = re.compile(r"^-?\d{1,3}[.,]\d{3}$")


def number_readings(text: str | None) -> list[Decimal]:
    """Every plausible value of a number. '2.400' is 2400 as a total but 2.400 as a unit
    price per litre or a weighed quantity; one separator before exactly 3 digits can be
    either, so both readings are returned. Other numbers have one reading."""
    n = parse_number(text)
    if n is None:
        return []
    s = re.sub(r"[^\d,.\-]", "", str(text))
    if _ONE_SEP_THREE_DIGITS.match(s):
        return [n, Decimal(s.replace(",", "."))]
    return [n]


def parse_percent(text: str | None) -> Decimal | None:
    """'10%' -> 10, '0.1' -> 10 (fractions are read as rates)."""
    n = parse_number(text)
    if n is None:
        return None
    if "%" not in str(text) and 0 < n < 1:
        n = n * 100
    return n.normalize()


_DATE_FORMATS_DAYFIRST = ["%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d",
                          "%Y %m %d", "%d/%m/%y", "%d-%m-%y", "%d.%m.%y", "%d %B %Y"]
# Receipts print the time next to the date ("2019-02-05 14:41", "2019/01/06-16:17:16");
# the time is not part of the invoice date.
_TRAILING_TIME = re.compile(r"[\sT-]+\d{1,2}:\d{2}(:\d{2})?$")


def parse_date(text: str | None, dayfirst: bool = False) -> date | None:
    """Parse a printed date. dayfirst=True for countries that print 04/11/2020 as 4 November."""
    if not text:
        return None
    s = _TRAILING_TIME.sub("", re.sub(r"\s+", " ", str(text).strip()))
    for fmt in _DATE_FORMATS_DAYFIRST if dayfirst else _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def norm_code(text: str | None) -> str | None:
    """Identifiers: keep letters and digits only, uppercase."""
    if text is None:
        return None
    s = re.sub(r"[^0-9A-Za-z]", "", str(text)).upper()
    return s or None


def norm_text(text: str | None) -> str | None:
    """Free text (names, addresses, descriptions): casefold, alphanumerics only.

    Line breaks and punctuation differ between how a model returns an address and
    how it is labelled; the words themselves must match.
    """
    if text is None:
        return None
    s = re.sub(r"[^0-9a-z]", "", str(text).casefold())
    return s or None


def canonical(field: str, value: str | None, dayfirst: bool = False):
    """Canonical comparable form of `value` for field name `field`.

    `field` is a bare name ("qty", "invoice_date"); item paths should be stripped first.
    Returns None when the value is missing. A date that does not parse falls back to its
    letters and digits, so two different unparseable dates never compare equal.
    """
    if value is None or str(value).strip() == "":
        return None
    if field in NUMBER_FIELDS:
        n = parse_number(value)
        return n.quantize(Decimal("0.01")) if n is not None else None
    if field in PERCENT_FIELDS:
        return parse_percent(value)
    if field in DATE_FIELDS:
        d = parse_date(value, dayfirst)
        return d.isoformat() if d else norm_code(value)
    if field in CODE_FIELDS:
        return norm_code(value)
    return norm_text(value)


def same(field: str, a: str | None, b: str | None, dayfirst: bool = False) -> bool:
    """True when two printed values mean the same thing (both missing counts as equal)."""
    return canonical(field, a, dayfirst) == canonical(field, b, dayfirst)


def pt_nif_valid(nif: str | None) -> bool:
    """Portuguese tax number (NIF/NIPC) check digit: mod 11 over the first 8 digits, weights 9..2.

    An optional "PT" prefix is allowed. Any other shape is not a valid PT NIF.
    """
    code = norm_code(nif) or ""
    code = code[2:] if code.startswith("PT") else code
    if not re.fullmatch(r"\d{9}", code):
        return False
    r = sum(int(d) * w for d, w in zip(code[:8], range(9, 1, -1))) % 11
    return int(code[8]) == (0 if r < 2 else 11 - r)


def iban_valid(iban: str | None) -> bool:
    """ISO 13616 mod-97 check."""
    code = norm_code(iban)
    if not code or len(code) < 15 or not code[:2].isalpha():
        return False
    rearranged = code[4:] + code[:4]
    digits = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(digits) % 97 == 1
