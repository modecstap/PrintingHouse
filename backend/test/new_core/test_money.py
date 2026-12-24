"""Money validation and arithmetic edge cases."""

from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidPriceException
from backend.new_core.values.money import Money


__all__ = [
    "test_accepts_int_and_comma_string_amount",
    "test_rejects_non_coercible_amount",
    "test_rejects_assigning_amount",
    "test_rejects_negative_decimal",
    "test_eq_and_add_return_not_implemented_for_other_types",
    "test_mul_and_div_accept_int_and_decimal",
    "test_mul_and_div_return_not_implemented_for_bad_factor",
    "test_mul_accepts_float_factor",
    "test_quantize_rounds_half_up_to_cents",
]

def test_accepts_int_and_comma_string_amount():
    """Integer and comma-separated strings coerce like Decimal input."""
    assert Money(1).amount == Decimal(1)
    assert Money(5).amount == Decimal(5)
    assert Money("0,5").amount == Decimal("0.50")


def test_rejects_non_coercible_amount():
    """Garbage input cannot be coerced to a non-negative amount."""
    with pytest.raises(InvalidPriceException, match="неотрицательным Decimal"):
        Money(object())  # type: ignore[arg-type]
    with pytest.raises(InvalidPriceException, match="неотрицательным Decimal"):
        Money("abc")  # type: ignore[arg-type]


def test_rejects_assigning_amount():
    """External assignment to amount is not allowed."""
    money = Money(Decimal(1))
    with pytest.raises(AttributeError):
        money.amount = Decimal(2)  # type: ignore[misc]
    with pytest.raises(AttributeError):
        money._amount = Decimal(2)  # type: ignore[misc]


def test_rejects_negative_decimal():
    """Handles test rejects negative decimal.
    """
    with pytest.raises(InvalidPriceException):
        Money(Decimal("-0.01"))


def test_eq_and_add_return_not_implemented_for_other_types():
    """Handles test eq and add return not implemented for other types.
    """
    money = Money(Decimal(1))

    assert money.__eq__(
        42) is NotImplemented  # pylint: disable=unnecessary-dunder-call
    assert money.__add__(
        42) is NotImplemented  # pylint: disable=unnecessary-dunder-call


def test_mul_and_div_accept_int_and_decimal():
    """Handles test mul and div accept int and decimal.
    """
    money = Money(Decimal(10))

    assert (money * 2).amount == Decimal(20)
    assert (money * Decimal("0.5")).amount == Decimal(5)
    assert (money / 4).amount == Decimal("2.5")


def test_mul_and_div_return_not_implemented_for_bad_factor():
    """Handles test mul and div return not implemented for bad factor.
    """
    money = Money(Decimal(1))

    # operator would raise TypeError and hide NotImplemented
    assert money.__mul__(
        object()) is NotImplemented  # pylint: disable=unnecessary-dunder-call
    assert money.__truediv__(
        object()) is NotImplemented  # pylint: disable=unnecessary-dunder-call


def test_mul_accepts_float_factor():
    """Handles test mul accepts float factor.
    """
    assert (Money(Decimal(2)) * 1.5).amount == Decimal(3)


def test_quantize_rounds_half_up_to_cents():
    """Handles test quantize rounds half up to cents.
    """
    assert Money(Decimal("1.005")).amount == Decimal("1.01")