"""Cut stack sizing with fractional paper thickness."""

from decimal import Decimal

from backend.new_core.order.print_run.print_run import cut_times, sheets_in_stack
from backend.test.new_core.test_print_run import build_worked_run


__all__ = ["test_cut_pricing_sheets_in_stack_with_fractional_thickness"]

def test_cut_pricing_sheets_in_stack_with_fractional_thickness():
    """Stack sheet count uses Decimal thickness (ceil(50 / 0.15) == 334)."""
    run, _, _, cut, _, _ = build_worked_run(
        paper_thickness=Decimal("0.15"),
        max_stack=50,
    )
    assert sheets_in_stack(50, Decimal("0.15")) == 334
    assert run.operations[cut] == cut_times(
        run.imposition_count(),
        50,
        Decimal("0.15"),
        run.imposition.cuts(),
    )