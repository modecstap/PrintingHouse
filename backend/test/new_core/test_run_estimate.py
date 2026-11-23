"""RunEstimate.create validation."""

import pytest

from backend.new_core.accountant.pricing.print_pricing import PrintPricing
from backend.new_core.accountant.run_estimate import RunEstimate
from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.test.new_core.test_print_run import build_worked_run


__all__ = [
    "test_create_rejects_strategies_for_different_runs",
    "test_create_requires_strategies_or_explicit_run",
    "test_create_accepts_empty_strategies_with_explicit_run",
]

def test_create_rejects_strategies_for_different_runs():
    """Handles test create rejects strategies for different runs.
    """
    run_a, printing, _, _, ctx = build_worked_run()
    run_b = PrintRun(
        id=PrintRunID(99),
        page_needed=run_a.page_needed,
        specification=run_a.specification,
        production=run_a.production,
    )
    strategy_a = PrintPricing(
        printer=ctx.printers[printing.printer_id],
        operator=ctx.press_operators[printing.operator_id],
        chroma=run_a.specification.chroma,
        print_run=run_a,
    )
    strategy_b = PrintPricing(
        printer=ctx.printers[printing.printer_id],
        operator=ctx.press_operators[printing.operator_id],
        chroma=run_b.specification.chroma,
        print_run=run_b,
    )

    with pytest.raises(ValueError, match="same run"):
        RunEstimate.create((strategy_a, strategy_b))


def test_create_requires_strategies_or_explicit_run():
    """Handles test create requires strategies or explicit run.
    """
    with pytest.raises(ValueError, match="strategies or an explicit run"):
        RunEstimate.create(())
