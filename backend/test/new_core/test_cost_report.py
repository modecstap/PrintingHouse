"""CostReport markup, production cost, and operator fallbacks."""

from decimal import Decimal

from backend.new_core.pricing import CostReport
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent


__all__ = [
    "test_apply_markup_uses_material_and_work_only",
    "test_apply_markup_zero_leaves_markup_unchanged",
    "test_arithmetic_returns_not_implemented_for_wrong_types",
]


def test_apply_markup_uses_material_and_work_only():
    """Ten percent of material and work becomes markup; sale total includes startup.

    Production cost stays material plus work before and after markup.
    """
    report = CostReport(
        material=Money(Decimal(100)),
        startup=Money(Decimal(20)),
        work=Money(Decimal(50)),
        markup=Money.zero(),
    )
    marked = report.apply_markup(Percent(10))

    assert marked.markup == Money(Decimal(15))
    assert marked.total() == Money(Decimal(185))
    assert report.cost_price() == Money(Decimal(150))
    assert marked.cost_price() == Money(Decimal(150))


def test_apply_markup_zero_leaves_markup_unchanged():
    """Zero percent markup adds nothing to an existing markup field."""
    report = CostReport(
        material=Money(Decimal(100)),
        startup=Money(Decimal(20)),
        work=Money(Decimal(50)),
        markup=Money(Decimal(5)),
    )
    marked = report.apply_markup(Percent(0))

    assert marked.markup == Money(Decimal(5))
    assert marked.total() == report.total()


def test_arithmetic_returns_not_implemented_for_wrong_types():
    """Handles test arithmetic returns not implemented for wrong types.
    """
    report = CostReport.zero()

    # operator would raise TypeError and hide NotImplemented
    assert report.__mul__(
        "bad") is NotImplemented  # pylint: disable=unnecessary-dunder-call
    assert report.__add__(
        "bad") is NotImplemented  # pylint: disable=unnecessary-dunder-call
    assert report.__truediv__(
        "bad") is NotImplemented  # pylint: disable=unnecessary-dunder-call