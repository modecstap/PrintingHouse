"""Cost reports for worked print runs."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.chroma import Chroma
from backend.new_core.values.money import Money
from backend.new_core import InvalidInput, Print
from backend.new_core.order.production import checked_production
from backend.test.new_core.test_print_run import (
    _append_block_operation,
    attach_die_cut_operator,
    build_run_without_block_operations,
    build_run_with_free_chroma_pricing,
    _estimate,
    build_worked_run,
    chroma_four_four,
    chroma_four_one,
    chroma_four_zero,
    chroma_one_one,
    chroma_one_zero,
    chroma_zero_zero,
)


__all__ = [
    "test_cost_report_prices_the_worked_run",
    "test_cost_report_drops_ink_and_printer_salary_for_zero_chroma",
    "test_cost_report_omits_lamination_when_it_is_not_passed",
    "test_cost_report_adds_paper_and_ink_for_a_second_print",
    "test_press_sheet_material_scales_chroma_shares_for_the_default_sheet",
    "test_press_sheet_material_scales_ink_with_the_sheet_area",
    "test_list_report_divides_by_the_imposition_count",
    "test_cost_report_is_zero_without_operations",
    "test_cost_report_rejects_a_setup_without_print",
    "test_cost_report_is_zero_for_lamination_with_no_sides",
    "test_cost_report_prices_two_film_sides_once_for_salary",
    "test_cost_report_uses_the_longer_press_sheet_side_for_film_length",
    "test_cost_report_adds_the_die_cutter_salary_once",
]

def test_cost_report_prices_the_worked_run():
    """Print, laminate, and cut price the press sheet at 10.83, 16, 44, and 21.25.

    Two press sheets add 30 percent of 70.83, so the sheet total is 92.08.
    Ink is the 4+0 share scaled to the 200 by 300 sheet against A4.
    Each target field is the press amount divided by 6. The block has 3
    sheets, so the block report is the target report times 3.
    """
    run, _, _, _, ctx = build_worked_run()

    assert run.production_count() == 12
    assert run.imposition_count() == 2
    estimate = _estimate(run, ctx)
    sheet = estimate.sheet_report()
    per_item = estimate.page_report()
    report = per_item * 3

    assert sheet.material == Money(Decimal("10.83"))
    assert sheet.startup == Money(Decimal(16))
    assert sheet.work == Money(Decimal(44))
    assert sheet.markup == Money(Decimal("21.25"))
    assert sheet.total() == Money(Decimal("92.08"))
    assert per_item.material == Money(Decimal("10.83") / Decimal(6))
    assert per_item.startup == Money(Decimal(16) / Decimal(6))
    assert per_item.work == Money(Decimal(44) / Decimal(6))
    assert per_item.markup == Money(Decimal("21.25") / Decimal(6))
    assert per_item.total() == Money(Decimal("92.08") / Decimal(6))
    assert (
        per_item.material + per_item.startup + per_item.work + per_item.markup
        == per_item.total()
    )
    assert report.material == per_item.material * 3
    assert report.startup == per_item.startup * 3
    assert report.work == per_item.work * 3
    assert report.markup == per_item.markup * 3
    assert report.total() == (
        report.material + report.startup + report.work + report.markup
    )


def test_cost_report_drops_ink_and_printer_salary_for_zero_chroma():
    """Preset 0+0 keeps paper and printer startup.

    It drops ink and press salary.

    The press sheet is 6.99, 16, 39, and 18.60. The total is 80.59.
    """
    run, _, _, _, ctx = build_worked_run(chroma=chroma_zero_zero())

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal("6.99"))
    assert sheet.startup == Money(Decimal(16))
    assert sheet.work == Money(Decimal(39))
    assert sheet.markup == Money(Decimal("18.60"))
    assert sheet.total() == Money(Decimal("80.59"))


def test_cost_report_omits_lamination_when_it_is_not_passed():
    """Print and cut, without calling the laminate factory.

    They price the press sheet.

    The press sheet is 9.84, 11, 40, and 18.25.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False)

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal("9.84"))
    assert sheet.startup == Money(Decimal(11))
    assert sheet.work == Money(Decimal(40))
    assert sheet.markup == Money(Decimal("18.25"))
    assert sheet.total() == Money(Decimal("79.09"))


def test_cost_report_adds_paper_and_ink_for_a_second_print():
    """A second print is rejected: a setup may have only one print."""
    run, printing, _, _, _ = build_worked_run(
        with_laminate=False, with_cut=False)
    second = Print(
        printer_id=printing.printer_id,
        operator_id=printing.operator_id,
        sheet=printing.sheet,
    )

    with pytest.raises(
        InvalidInput,
        match="ProductionSetup: печатей больше одной, печатей=2",
    ):
        _append_block_operation(run, second)


@pytest.mark.parametrize(
    ("chroma", "material"),
    [
        (chroma_zero_zero(), "0.00"),
        (chroma_one_zero(), "0.96"),
        (chroma_one_one(), "1.92"),
        (chroma_four_zero(), "3.84"),
        (chroma_four_one(), "4.80"),
        (chroma_four_four(), "7.68"),
    ],
)
def test_press_sheet_material_scales_chroma_shares_for_the_default_sheet(
    chroma: Chroma,
    material: str,
):
    """One print with free paper, startup, and salary.

    The default sheet is 200 by 300 millimeters. Each 100 percent channel
    is 0.96 of an A4 share.

    :param chroma: the chroma.
    :param material: the material.
    """
    run, _, _, _, ctx = build_run_with_free_chroma_pricing(chroma=chroma)

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal(material))


@pytest.mark.parametrize(
    ("press_width", "press_height", "material"),
    [
        (210, 297, "4.00"),
        (210, 594, "8.00"),
    ],
)
def test_press_sheet_material_scales_ink_with_the_sheet_area(
    press_width: int,
    press_height: int,
    material: str,
):
    """4+0 ink on free paper follows the sheet area divided by A4.

    :param press_width: the press width.
    :param press_height: the press height.
    :param material: the material.
    """
    run, _, _, _, ctx = build_worked_run(
        press_width=press_width,
        press_height=press_height,
        chroma=chroma_four_zero(),
        press_price=0,
        printer_startup=0,
        press_salary=0,
        with_laminate=False,
        with_cut=False,
    )

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal(material))


def test_list_report_divides_by_the_imposition_count():
    """One press sheet is divided by the 6 targets on it.

    Then times 3 block sheets.

    The press sheet is 9.84, 10, 5, and 7.45. The sheet total is 32.29.
    """
    run, _, _, _, ctx = build_worked_run(
        page_needed=3,
        printer_startup=10,
        with_laminate=False,
        with_cut=False,
    )

    estimate = _estimate(run, ctx)
    sheet = estimate.sheet_report()
    per_item = estimate.page_report()
    report = per_item * 3

    assert run.imposition_count() == 1
    assert run.imposition.count() == 6
    assert sheet.material == Money(Decimal("9.84"))
    assert sheet.startup == Money(Decimal(10))
    assert sheet.work == Money(Decimal(5))
    assert sheet.markup == Money(Decimal("7.45"))
    assert sheet.total() == Money(Decimal("32.29"))
    assert per_item.material == Money(Decimal("9.84") / Decimal(6))
    assert per_item.startup == Money(Decimal(10) / Decimal(6))
    assert per_item.work == Money(Decimal(5) / Decimal(6))
    assert per_item.markup == Money(Decimal("7.45") / Decimal(6))
    assert per_item.total() == Money(Decimal("32.29") / Decimal(6))
    assert report.material == per_item.material * 3
    assert report.startup == per_item.startup * 3
    assert report.work == per_item.work * 3
    assert report.markup == per_item.markup * 3
    assert report.total() == per_item.total() * 3


def test_cost_report_is_zero_without_operations():
    """One zero-price print prices every money field at zero

    and still produce 12 sheets.
    """
    run, printing, _, _, ctx = build_run_without_block_operations()

    assert run.production.operations() == (printing,)
    assert run.production_count() == 12
    report = _estimate(run, ctx).page_report()

    assert report.material == Money.zero()
    assert report.startup == Money.zero()
    assert report.work == Money.zero()
    assert report.markup == Money.zero()
    assert report.total() == Money.zero()


def test_cost_report_rejects_a_setup_without_print():
    """A setup with no print is rejected."""
    run, _, _, _, _ = build_run_without_block_operations()

    with pytest.raises(InvalidInput, match="ProductionSetup: нет печати"):
        checked_production(run.specification, ())


def test_cost_report_is_zero_for_lamination_with_no_sides():
    """Lamination DONT leaves the press sheet at 9.84, 11, 40, and 18.25."""
    run, _, _, _, ctx = build_worked_run(lamination=Lamination.DONT)

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal("9.84"))
    assert sheet.startup == Money(Decimal(11))
    assert sheet.work == Money(Decimal(40))
    assert sheet.markup == Money(Decimal("18.25"))
    assert sheet.total() == Money(Decimal("79.09"))


def test_cost_report_prices_two_film_sides_once_for_salary():
    """Two film sides price material at 1.98, startup at 5,

    and salary once at 4.
    """
    run, _, _, _, ctx = build_worked_run(
        lamination=Lamination.ONE_ONE,
        press_price=0,
        printer_startup=0,
        chroma=chroma_zero_zero(),
        with_cut=False,
    )

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal("1.98"))
    assert sheet.startup == Money(Decimal(5))
    assert sheet.work == Money(Decimal(4))
    assert sheet.markup == Money(Decimal("3.29"))
    assert sheet.total() == Money(Decimal("14.27"))


def test_cost_report_uses_the_longer_press_sheet_side_for_film_length():
    """A 400 by 200 press sheet prices one-sided film at 1.29.

    Laminator salary and startup stay 4 and 5.
    """
    run, _, _, _, ctx = build_worked_run(
        press_width=400,
        press_height=200,
        press_price=0,
        printer_startup=0,
        chroma=chroma_zero_zero(),
        with_cut=False,
    )

    sheet = _estimate(run, ctx).sheet_report()

    assert sheet.material == Money(Decimal("1.29"))
    assert sheet.work == Money(Decimal(4))
    assert sheet.startup == Money(Decimal(5))


def test_cost_report_adds_the_die_cutter_salary_once():
    """A die cut adds only the salary 8.

    The target work is 8 divided by 6.
    """
    run, _, _, _, ctx = build_run_without_block_operations()
    attach_die_cut_operator(run, ctx)

    estimate = _estimate(run, ctx)
    sheet = estimate.sheet_report()
    per_item = estimate.page_report()

    assert sheet.material == Money(Decimal(0))
    assert sheet.startup == Money(Decimal(0))
    assert sheet.work == Money(Decimal(8))
    assert sheet.markup == Money(Decimal("2.4"))
    assert sheet.total() == Money(Decimal("10.4"))
    assert per_item.work == Money(Decimal(8) / Decimal(6))
