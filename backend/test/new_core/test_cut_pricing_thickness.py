"""Cut stack sizing with fractional paper thickness."""

from decimal import Decimal

from backend.new_core.order.print_run.print_run import sheets_in_stack


__all__ = ["test_cut_pricing_sheets_in_stack_with_fractional_thickness"]


def test_cut_pricing_sheets_in_stack_with_fractional_thickness():
    """Stack sheet count uses Decimal thickness (ceil(50 / 0.15) == 334)."""
    assert sheets_in_stack(50, Decimal("0.15")) == 334
