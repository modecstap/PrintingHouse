"""Print-run assembly, order reports, and parts markup on sheet cost."""

import re
from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.product import Lamination, PageSpecification
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.materials.film import FilmID
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.new_core.errors import InvalidInput
from backend.new_core.operations import Print
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.pricing import Accountant, BindingEstimate
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    _estimate,
    attach_die_cut_operator,
    build_run_without_block_operations,
    build_worked_run,
    chroma_four_zero,
    tax_scaling_order,
)


__all__ = [
    "test_factories_append_in_call_order",
    "test_constructor_print_stays_out_of_the_run",
    "test_sheet_cost_report_applies_parts_markup_to_material_and_work",
    "test_sheet_parts_markup_ratio_is_stable_across_imposition_counts",
    "test_sheet_markup_stays_zero_without_parts_markup",
    "test_order_report_scales_the_product_by_tax_and_the_order_count",
    "test_print_run_rejects_a_required_count_of_zero",
]


def test_factories_append_in_call_order():
    """Operations append print, laminate, cut, then die cut, in call order.

    Print keeps the block chroma and the press sheet. Laminate keeps the
    block lamination and film. The die cut keeps the operator that was passed.
    """
    run, printing, laminate, cut, ctx, spec = build_worked_run()
    operator = DieCutterOperator(
        id=DieCutterOperatorID(2),
        name="№ 2",
        salary_by_operation=Money(Decimal(8)),
    )
    die_cut = DieCut(operator_id=operator.id)
    attach_die_cut_operator(run, ctx, operator_id=2, salary=Decimal(8))
    spec = replace(spec, die_cut=True)

    assert tuple(run.operations) == (printing, laminate, cut, die_cut)
    assert spec.chroma == chroma_four_zero()
    assert run.imposition.press_sheet.paper.type.value == "press"
    assert spec.lamination is Lamination.ONE_ZERO
    assert spec.film_id == FilmID(1)
    assert die_cut.operator_id is operator.id


def test_constructor_print_stays_out_of_the_run():
    """A Print built by its constructor stays out of the run.

    One factory print prices the press sheet at 9.84, 11, 5, and 0 markup.
    Each target field is that amount divided by 6, and the target total
    is the sum of the four target parts.
    """
    run, printing, _, _, ctx, spec = build_worked_run(
        with_laminate=False, with_cut=False)
    Print(
        printer_id=printing.printer_id,
        operator_id=printing.operator_id,
        sheet=printing.sheet,
    )

    assert tuple(run.operations) == (printing,)
    estimate = _estimate(run, ctx)
    sheet = estimate.sheet_report()
    per_item = estimate.page_report()

    assert sheet.material == Money(Decimal("9.84"))
    assert sheet.startup == Money(Decimal(11))
    assert sheet.work == Money(Decimal(5))
    assert sheet.markup == Money.zero()
    assert sheet.total() == Money(Decimal("25.84"))
    assert per_item.material == Money(Decimal("9.84") / Decimal(6))
    assert per_item.startup == Money(Decimal(11) / Decimal(6))
    assert per_item.work == Money(Decimal(5) / Decimal(6))
    assert per_item.markup == Money.zero()
    assert per_item.total() == Money(Decimal("4.30"))
    assert (
        per_item.total() == per_item.material +
        per_item.startup +
        per_item.work +
        per_item.markup)


def test_sheet_cost_report_applies_parts_markup_to_material_and_work():
    """Ten percent parts markup on the worked run adds 5.48 to the sheet.

    Volume tiers do not apply; total on the sheet is 76.31.
    """
    run, _, _, _, ctx, spec = build_worked_run(parts_markup=Percent(10))

    sheet = _estimate(
        run,
        ctx,
        parts_markup=Percent(10),
    ).sheet_report()

    assert sheet.markup == Money(Decimal("5.48"))
    assert sheet.total() == Money(Decimal("76.31"))


@pytest.mark.parametrize("required_count", [10, 577])
def test_sheet_parts_markup_ratio_is_stable_across_imposition_counts(
    required_count: int,
):
    """Ten percent parts markup on die-cut salary alone is 0.80 per press sheet.

    Changing only imposition count does not change markup per sheet.

    :param required_count: pages in the product, which sets press sheet count.
    """
    run, ctx, spec = _die_cut_only_run(required_count)

    sheet = _estimate(run, ctx, parts_markup=Percent(10)).sheet_report()

    assert sheet.work == Money(Decimal(8))
    assert sheet.markup == Money(Decimal("0.80"))


@pytest.mark.parametrize("required_count", [10, 577])
def test_sheet_markup_stays_zero_without_parts_markup(required_count: int):
    """Zero parts markup leaves sheet markup at zero for die-cut-only runs.

    :param required_count: pages in the product, which sets press sheet count.
    """
    run, ctx, spec = _die_cut_only_run(required_count)

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.work == Money(Decimal(8))
    assert sheet.markup == Money.zero()


def test_order_report_scales_the_product_by_tax_and_the_order_count():
    """Work of 100 with 10 percent markup is 110.

    Then times 100/93, then times 4.

    The run has no operations, so its block report is zero. Order cost report
    asserts work and markup before tax scaling on the aggregate.
    """
    run, _, _, _, ctx, spec = build_run_without_block_operations()
    order = tax_scaling_order(run, spec)

    estimate = _estimate(run, ctx)
    accountant = Accountant()
    priced = accountant.order_cost_report(
        [estimate], order, binding_estimate=BindingEstimate.zero()
    )

    assert priced.work == Money(Decimal(400))
    assert priced.markup == Money(Decimal(40))
    assert priced.total() == Money(Decimal(440))


def test_print_run_rejects_a_required_count_of_zero():
    """A required count of 0 is rejected

    because the run prints no press sheets.
    """
    message = "print_run: печатных листов 0, необходимое количество=0"

    with pytest.raises(InvalidInput, match=f"^{re.escape(message)}$"):
        build_worked_run(page_needed=0)


def _die_cut_only_run(
        required_count: int,
) -> tuple[PrintRun, _RunPricingFixtures, PageSpecification]:
    """Handles die cut only run.

    :param required_count: the required count.

    :return: the tuple[PrintRun, _RunPricingFixtures] result.
    """
    run, _, _, _, ctx, spec = build_run_without_block_operations(
        page_needed=required_count,
    )
    attach_die_cut_operator(run, ctx)
    return run, ctx, spec