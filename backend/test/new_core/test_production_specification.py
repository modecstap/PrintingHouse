"""Production setup matches the press sheet and operations."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core import (
    Cut,
    Format,
    Imposition,
    InvalidInput,
    Laminate,
    Paper,
    PaperDensity,
    PaperType,
    PageSpecification,
    Print,
)
from backend.new_core.order.production import checked_production
from backend.new_core.chroma import Chroma, ChromaID
from backend.new_core.edges import Edges, EdgesID
from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.test_imposition import imposition_test_sheet
from backend.test.new_core.test_print_run import (
    _estimate,
    build_worked_run,
    chroma_four_zero,
)


__all__ = [
    "test_paper_type_matches_after_stripping_spaces",
    "test_paper_type_rejects_different_case",
    "test_paper_density_matches_the_same_value",
    "test_paper_density_rejects_a_different_value",
    "test_sheet_thickness_price_and_format_are_not_compared",
    "test_production_rejects_no_print",
    "test_production_rejects_two_prints",
    "test_production_rejects_two_laminates",
    "test_production_rejects_two_cuts",
    "test_production_rejects_two_die_cuts",
    "test_production_rejects_laminate_when_lamination_is_dont",
    "test_production_rejects_missing_laminate_when_one_zero",
    "test_part_specification_rejects_one_zero_without_film",
    "test_production_rejects_die_cut_when_flag_is_false",
    "test_production_rejects_missing_die_cut_when_flag_is_true",
    "test_production_imposition_count_matches_direct_imposition",
    "test_build_worked_run_keeps_the_worked_run_prices",
]


def _chroma() -> Chroma:
    """Handles chroma.

    :return: the Chroma result.
    """
    return chroma_four_zero()


def _spec(
    sheet: Sheet,
    *,
    paper_type: PaperType | None = None,
    paper_density: PaperDensity | None = None,
    lamination: Lamination = Lamination.DONT,
    film_id: FilmID | None = None,
    die_cut: bool = False,
    target: Format | None = None,
    edges: Edges | None = None,
) -> PageSpecification:
    """Handles spec.

    :param sheet: the sheet.
    :param paper_type: the paper type.
    :param paper_density: the paper density.
    :param lamination: the lamination.
    :param film_id: id of the film.
    :param die_cut: the die cut.
    :param target: the target.
    :param edges: the edges.

    :return: the PageSpecification result.
    """
    return PageSpecification(
        target=target or Format(name="t", height=100, width=100),
        paper_type=paper_type or sheet.paper.type,
        paper_density=paper_density or sheet.paper.density,
        chroma=_chroma(),
        lamination=lamination,
        film_id=film_id,
        die_cut=die_cut,
        edges=edges or Edges(id=EdgesID(0), name="", bleeds=0, spacing=0),
    )


def _print(sheet: Sheet | None = None) -> Print:
    """Handles print.

    :param sheet: the sheet.

    :return: the Print result.
    """
    return Print(
        printer_id=PrinterID(1),
        operator_id=PressOperatorID(1),
        sheet=sheet or imposition_test_sheet(200, 300),
    )


def _setup(
    *,
    sheet: Sheet | None = None,
    specification: PageSpecification | None = None,
    operations: tuple | None = None,
):
    """Handles setup.

    :param sheet: the sheet.
    :param specification: the specification.
    :param operations: the operations.

    :return: the ProductionSetup result.
    """
    press_sheet = sheet or imposition_test_sheet(200, 300)
    if operations is None:
        operations = (_print(press_sheet),)
    spec = specification or _spec(press_sheet)
    return checked_production(spec, operations)


def test_paper_type_matches_after_stripping_spaces():
    """Leading and trailing spaces on the paper type still match."""
    sheet = imposition_test_sheet(200, 300)
    _setup(
        sheet=sheet,
        specification=_spec(sheet, paper_type=PaperType(" sheet ")),
    )


def test_paper_type_rejects_different_case():
    """Press does not match press."""
    sheet = replace(
        imposition_test_sheet(200, 300),
        paper=replace(
            imposition_test_sheet(200, 300).paper,
            type=PaperType("press"),
        ),
    )
    with pytest.raises(
        InvalidInput,
        match=(
            "тип бумаги листа не совпадает со спецификацией, "
            "спецификация=Press, лист=press"
        ),
    ):
        _setup(
            sheet=sheet,
            specification=_spec(sheet, paper_type=PaperType("Press")),
        )


def test_paper_density_matches_the_same_value():
    """The same density matches."""
    sheet = imposition_test_sheet(200, 300)
    _setup(
        sheet=sheet,
        specification=_spec(sheet, paper_density=PaperDensity(60)),
    )


def test_paper_density_rejects_a_different_value():
    """A different density is rejected with the density text."""
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match=(
            "плотность бумаги листа не совпадает со спецификацией, "
            "спецификация=80 г/м², лист=60 г/м²"
        ),
    ):
        _setup(
            sheet=sheet,
            specification=_spec(sheet, paper_density=PaperDensity(80)),
        )


def test_sheet_thickness_price_and_format_are_not_compared():
    """Another thickness, kilo price, and sheet format still build a part."""
    base = imposition_test_sheet(200, 300)
    sheet = Sheet(
        id=SheetID(1),
        paper=Paper(
            density=base.paper.density,
            thickness=Decimal("0.20"),
            type=base.paper.type,
            price_per_kilo=Money(Decimal(50)),
        ),
        format=Format(name="other", height=400, width=300),
    )
    _setup(sheet=sheet, specification=_spec(sheet))


def test_production_rejects_no_print():
    """No print is rejected."""
    with pytest.raises(InvalidInput, match="ProductionSetup: нет печати"):
        _setup(operations=())


def test_production_rejects_two_prints():
    """Two prints are rejected."""
    printing = _print()
    with pytest.raises(
        InvalidInput,
        match="ProductionSetup: печатей больше одной, печатей=2",
    ):
        _setup(operations=(printing, printing))


def test_production_rejects_two_laminates():
    """Two laminates are rejected."""
    laminate = Laminate(
        laminator_id=LaminatorID(1),
        operator_id=LaminatorOperatorID(1),
        film=FilmID(1),
    )
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match="ламинаций больше одной, ламинаций=2",
    ):
        _setup(
            sheet=sheet,
            specification=_spec(
                sheet,
                lamination=Lamination.ONE_ZERO,
                film_id=FilmID(1),
            ),
            operations=(_print(), laminate, laminate),
        )


def test_production_rejects_two_cuts():
    """Two cuts are rejected."""
    cut = Cut(cutter_id=CutterID(1), operator_id=CutterOperatorID(1))
    with pytest.raises(InvalidInput, match="резок больше одной, резок=2"):
        _setup(operations=(_print(), cut, cut))


def test_production_rejects_two_die_cuts():
    """Two die cuts are rejected."""
    die_cut = DieCut(operator_id=DieCutterOperatorID(1))
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match="высечек больше одной, высечек=2",
    ):
        _setup(
            sheet=sheet,
            specification=_spec(sheet, die_cut=True),
            operations=(_print(), die_cut, die_cut),
        )


def test_production_rejects_laminate_when_lamination_is_dont():
    """A laminate operation is rejected when lamination is DONT."""
    with pytest.raises(
        InvalidInput,
        match="при ламинации «Нет» операции ламинации нет",
    ):
        _setup(
            operations=(
                _print(),
                Laminate(
                    laminator_id=LaminatorID(1),
                    operator_id=LaminatorOperatorID(1),
                    film=FilmID(1),
                ),
            ),
        )


def test_production_rejects_missing_laminate_when_one_zero():
    """ONE_ZERO without a laminate operation is rejected."""
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(InvalidInput, match="ProductionSetup: нет ламинации"):
        _setup(
            sheet=sheet,
            specification=_spec(
                sheet,
                lamination=Lamination.ONE_ZERO,
                film_id=FilmID(1),
            ),
            operations=(_print(),),
        )


def test_part_specification_rejects_one_zero_without_film():
    """ONE_ZERO without film_id is rejected on PageSpecification."""
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(InvalidInput, match="PageSpecification: нет плёнки"):
        _spec(sheet, lamination=Lamination.ONE_ZERO, film_id=None)


def test_production_rejects_die_cut_when_flag_is_false():
    """A die-cut operation is rejected when die_cut is false."""
    with pytest.raises(
        InvalidInput,
        match="при высечке «Нет» операции высечки нет",
    ):
        _setup(
            operations=(
                _print(),
                DieCut(operator_id=DieCutterOperatorID(1)),
            ),
        )


def test_production_rejects_missing_die_cut_when_flag_is_true():
    """die_cut true without an operation is rejected."""
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match="при высечке «Да» нет оператора",
    ):
        _setup(
            sheet=sheet,
            specification=_spec(sheet, die_cut=True),
            operations=(_print(),),
        )


def test_production_imposition_count_matches_direct_imposition():
    """The same sizes yield the same imposition count as Imposition."""
    sheet = imposition_test_sheet(320, 450)
    edges = Edges(id=EdgesID(0), name="", bleeds=5, spacing=11)
    target = Format(name="t", height=100, width=100)
    setup = _setup(
        sheet=sheet,
        specification=_spec(sheet, target=target, edges=edges),
    )
    direct = Imposition(target=target, press_sheet=sheet, edges=edges)
    built = Imposition(
        target=target,
        press_sheet=setup.print.sheet,
        edges=edges,
    )
    assert built.count() == direct.count()


def test_build_worked_run_keeps_the_worked_run_prices():
    """The worked-run assembly still prices 10.83, 16, 44, and 21.25."""
    run, _, _, _, ctx = build_worked_run()
    sheet = _estimate(run, ctx).sheet_report()
    assert sheet.material == Money(Decimal("10.83"))
    assert sheet.startup == Money(Decimal(16))
    assert sheet.work == Money(Decimal(44))
    assert sheet.markup == Money(Decimal("21.25"))
