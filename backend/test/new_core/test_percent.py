"""Percent zero, addition, and division."""

from backend.new_core.values.percent import Percent


__all__ = [
    "test_zero_is_zero_value",
    "test_add_sums_values",
    "test_divide_rounds_half_up",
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
