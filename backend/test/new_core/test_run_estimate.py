"""RunEstimate.create validation."""

import pytest

from backend.new_core.pricing import PrintPricing, RunEstimate
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.test.new_core.test_print_run import build_worked_run


__all__ = [
    "test_create_rejects_strategies_for_different_runs",
    "test_create_requires_strategies_or_explicit_run",
]

def test_create_rejects_strategies_for_different_runs():
    """Handles test create rejects strategies for different runs.
    """
    run_a, printing, _, _, ctx, spec = build_worked_run()
    sheet = ctx.sheets[run_a.imposition.press_sheet]
    run_b = PrintRun(
        id=PrintRunID(99),
        imposition=run_a.imposition,
        page_needed=run_a.page_needed,
        page_target=run_a.page_target,
    )
    run_b.print(printing, spec.chroma, sheet=sheet)
    strategy_a = PrintPricing(
        printer=ctx.printers[printing.printer_id],
        operator=ctx.press_operators[printing.operator_id],
        chroma=spec.chroma,
        print_run=run_a,
        times=run_a.operations[printing],
        sheet=sheet,
    )
    strategy_b = PrintPricing(
        printer=ctx.printers[printing.printer_id],
        operator=ctx.press_operators[printing.operator_id],
        chroma=spec.chroma,
        print_run=run_b,
        times=run_b.operations[printing],
        sheet=sheet,
    )

    with pytest.raises(ValueError, match="same run"):
        RunEstimate.create(
            (strategy_a, strategy_b),
            press_sheet=sheet,
        )


def test_create_requires_strategies_or_explicit_run():
    """Handles test create requires strategies or explicit run.
    """
    run, _, _, _, ctx, _ = build_worked_run()
    sheet = ctx.sheets[run.imposition.press_sheet]
    with pytest.raises(ValueError, match="strategies or an explicit run"):
        RunEstimate.create((), press_sheet=sheet)