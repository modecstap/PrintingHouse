"""decimal_from_amount_str accepts comma or dot separators."""

from decimal import Decimal

import pytest

from backend.new_core.values.money import Money
from backend.server.decimal_input import decimal_from_amount_str


__all__ = [
    "test_decimal_from_amount_str_accepts_comma",
    "test_decimal_from_amount_str_rejects_grouping",
    "test_money_helpers_accept_comma",
]

def test_decimal_from_amount_str_accepts_comma():
    assert decimal_from_amount_str("0,1") == Decimal("0.1")
    assert decimal_from_amount_str(" 2.50 ") == Decimal("2.50")


def test_decimal_from_amount_str_rejects_grouping():
    with pytest.raises(ValueError):
        decimal_from_amount_str("1 000,5")
    with pytest.raises(ValueError):
        decimal_from_amount_str("1,000.5")


def test_money_helpers_accept_comma():
    assert Money(decimal_from_amount_str("0,1")).amount == Decimal("0.10")
    assert Money(decimal_from_amount_str("0,151")).amount == Decimal("0.15")