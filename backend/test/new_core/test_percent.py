"""Percent zero, addition, and division."""

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.values.percent import Percent


__all__ = [
    "test_zero_is_zero_value",
    "test_add_sums_values",
    "test_divide_rounds_half_up",
    "test_rejects_negative_value",
    "test_rejects_non_int_value",
    "test_accepts_large_non_negative_int",
]


def test_zero_is_zero_value():
    """Handles test zero is zero value.
    """
    assert Percent.zero() == Percent(0)


def test_add_sums_values():
    """Handles test add sums values.
    """
    assert Percent(10) + Percent(20) == Percent(30)


def test_divide_rounds_half_up():
    """Handles test divide rounds half up.
    """
    assert Percent(100) / 2 == Percent(50)
    assert Percent(5) / 2 == Percent(3)


def test_rejects_negative_value():
    """Negative percents are rejected in the constructor."""
    with pytest.raises(InvalidInput, match="процент меньше 0, процент=-1"):
        Percent(-1)


def test_rejects_non_int_value():
    """Non-integer percents including bool are rejected."""
    with pytest.raises(InvalidInput, match="процент не целое число"):
        Percent(1.5)  # type: ignore[arg-type]
    with pytest.raises(InvalidInput, match="процент не целое число"):
        Percent(True)  # type: ignore[arg-type]


def test_accepts_large_non_negative_int():
    """Percents above 100 are allowed when non-negative."""
    assert Percent(200).value == 200
