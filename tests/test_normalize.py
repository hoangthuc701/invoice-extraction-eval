from decimal import Decimal

import pytest

from invoice_extract.normalize import canonical, iban_valid, parse_date, parse_number, parse_percent, same


@pytest.mark.parametrize("text,expected", [
    ("$ 889,20", "889.20"),
    ("$ 1 579 929,37", "1579929.37"),
    ("1,234.56", "1234.56"),
    ("1.234,56", "1234.56"),
    ("2,00", "2.00"),
    ("1,234", "1234"),
    ("$9,35", "9.35"),
    ("-5", "-5"),
])
def test_parse_number(text, expected):
    assert parse_number(text) == Decimal(expected)


@pytest.mark.parametrize("text", [None, "", "n/a", "$"])
def test_parse_number_missing(text):
    assert parse_number(text) is None


def test_percent():
    assert parse_percent("10%") == Decimal("10")
    assert parse_percent("0.1") == Decimal("10")
    assert parse_percent("10") == Decimal("10")


def test_dates():
    assert parse_date("09/18/2015").isoformat() == "2015-09-18"
    assert parse_date("2015-09-18").isoformat() == "2015-09-18"
    assert parse_date("18th of never") is None


def test_same_ignores_formatting_not_content():
    assert same("total_gross", "$ 978,12", "978.12")
    assert not same("total_gross", "$ 978,12", "978.21")
    assert same("seller", "Bradley-Andrade\n9879 Elizabeth Common", "Bradley-Andrade 9879 Elizabeth Common")
    assert not same("seller", "Bradley-Andrade 9879", "Bradley-Andrade 9897")
    assert same("seller_tax_id", "985-73-8194", "985 73 8194")
    assert same("invoice_date", "09/18/2015", "2015-09-18")
    assert same("client_tax_id", None, "")
    assert canonical("qty", "2,00") == Decimal("2.00")


def test_iban_checksum():
    assert iban_valid("GB82 WEST 1234 5698 7654 32")
    assert not iban_valid("GB82 WEST 1234 5698 7654 33")
    assert not iban_valid(None)


def test_dayfirst_dates_and_unparseable_dates():
    from invoice_extract.normalize import same
    assert same("invoice_date", "04/11/2020", "2020-11-04", dayfirst=True)
    assert not same("invoice_date", "04/11/2020", "2020-11-04")  # month-first reading
    assert not same("invoice_date", "Nov 4th", "Dec 5th")  # unparseable but different


def test_time_after_date_is_ignored():
    from invoice_extract.normalize import same
    assert same("invoice_date", "2019-02-05 14:41", "2019-02-05", dayfirst=True)
    assert same("invoice_date", "2019/01/06-16:17:16", "2019-01-06", dayfirst=True)
    assert same("invoice_date", "20-06-2019 14:50:49", "2019-06-20", dayfirst=True)
    assert same("invoice_date", "2019 10 15", "2019-10-15", dayfirst=True)


def test_pt_nif_check_digit():
    from invoice_extract.normalize import pt_nif_valid
    assert pt_nif_valid("508870526")
    assert pt_nif_valid("PT 503 003 808")
    assert not pt_nif_valid("508870525")  # one digit off
    assert not pt_nif_valid("985-73-8194")  # 9 digits but not a PT NIF
    assert not pt_nif_valid(None)


def test_three_decimals_have_two_readings():
    from decimal import Decimal
    from invoice_extract.normalize import number_readings
    assert number_readings("1.424 EUR / L") == [Decimal("1424"), Decimal("1.424")]
    assert number_readings("44.43") == [Decimal("44.43")]
    assert number_readings("1.234.567") == [Decimal("1234567")]
