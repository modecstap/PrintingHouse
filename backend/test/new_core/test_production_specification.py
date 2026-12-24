"""Page operations match the press sheet and finishing flags."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition, Spread
from backend.new_core.materials import Paper, PaperDensity, PaperType
from backend.new_core.operations import PageOperations
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print
from backend.new_core.product import PageSpecification
from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.product import Lamination
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.new_core.values.money import Money
from backend.new_core.order.print_run import PrintRunFactory
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterRepository,
    InMemoryFilmRepository,
    InMemoryLaminatorRepository,
    InMemorySheetRepository,
)


def _print_run_factory(*sheets: Sheet) -> PrintRunFactory:
    sheet_repo = InMemorySheetRepository(
        items={sheet.id: sheet for sheet in sheets},
    )
    return PrintRunFactory(
        InMemoryCutterRepository(),
        InMemoryFilmRepository(),
        InMemoryLaminatorRepository(),
        sheet_repo,
    )
from backend.test.new_core.test_imposition import imposition_test_sheet
from backend.test.new_core.test_print_run import chroma_four_zero


__all__ = [
    "test_paper_type_matches_after_stripping_spaces",
    "test_paper_type_rejects_different_case",
    "test_paper_density_matches_the_same_value",
    "test_paper_density_rejects_a_different_value",
    "test_sheet_thickness_price_and_format_are_not_compared",
    "test_production_rejects_laminate_when_lamination_is_dont",
    "test_production_rejects_missing_laminate_when_one_zero",
    "test_part_specification_rejects_one_zero_without_film",
    "test_production_rejects_die_cut_when_flag_is_false",
    "test_production_rejects_missing_die_cut_when_flag_is_true",
    "test_production_imposition_count_matches_direct_imposition",
]


def _chroma() -> Chroma:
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
    return PageSpecification(
        target=target or Format(name="t", height=100, width=100),
        paper_type=paper_type or sheet.paper.type,
        paper_density=paper_density or sheet.paper.density,
        chroma=_chroma(),
        lamination=lamination,
        film_id=film_id,
        die_cut=die_cut,
        edges=edges or Edges(name="", bleeds=0, spacing=0),
    )


def _print(sheet: Sheet | None = None) -> Print:
    resolved = sheet or imposition_test_sheet(200, 300)
    return Print(
        printer_id=PrinterID(1),
        operator_id=PressOperatorID(1),
        sheet=resolved.id,
    )


def _page_operations(
    *,
    sheet: Sheet | None = None,
    laminate: Laminate | None = None,
    die_cut: DieCut | None = None,
    cut: Cut | None = None,
) -> PageOperations:
    press_sheet = sheet or imposition_test_sheet(200, 300)
    return PageOperations(
        press_sheet=press_sheet.id,
        print=_print(press_sheet),
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )


def _check(
    *,
    sheet: Sheet | None = None,
    specification: PageSpecification | None = None,
    laminate: Laminate | None = None,
    die_cut: DieCut | None = None,
    cut: Cut | None = None,
) -> None:
    press_sheet = sheet or imposition_test_sheet(200, 300)
    spec = specification or _spec(press_sheet)
    ops = _page_operations(
        sheet=press_sheet,
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )
    spread = Spread.from_format(spec.target, 1)
    Imposition(
        spread=spread,
        press_sheet=press_sheet.id,
        edges=spec.edges,
    )
    _print_run_factory(press_sheet).validate_page_operations(ops, spec)


def test_paper_type_matches_after_stripping_spaces():
    sheet = imposition_test_sheet(200, 300)
    _check(
        sheet=sheet,
        specification=_spec(sheet, paper_type=PaperType(" sheet ")),
    )


def test_paper_type_rejects_different_case():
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
        _check(
            sheet=sheet,
            specification=_spec(sheet, paper_type=PaperType("Press")),
        )


def test_paper_density_matches_the_same_value():
    sheet = imposition_test_sheet(200, 300)
    _check(
        sheet=sheet,
        specification=_spec(sheet, paper_density=PaperDensity(60)),
    )


def test_paper_density_rejects_a_different_value():
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match=(
            "плотность бумаги листа не совпадает со спецификацией, "
            "спецификация=80 г/м², лист=60 г/м²"
        ),
    ):
        _check(
            sheet=sheet,
            specification=_spec(sheet, paper_density=PaperDensity(80)),
        )


def test_sheet_thickness_price_and_format_are_not_compared():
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
    _check(sheet=sheet, specification=_spec(sheet))


def test_production_rejects_laminate_when_lamination_is_dont():
    with pytest.raises(
        InvalidInput,
        match="при ламинации «Нет» операции ламинации нет",
    ):
        _check(
            laminate=Laminate(
                laminator_id=LaminatorID(1),
                operator_id=LaminatorOperatorID(1),
                film=FilmID(1),
            ),
        )


def test_production_rejects_missing_laminate_when_one_zero():
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(InvalidInput, match="print_run: нет ламинации"):
        _check(
            sheet=sheet,
            specification=_spec(
                sheet,
                lamination=Lamination.ONE_ZERO,
                film_id=FilmID(1),
            ),
        )


def test_part_specification_rejects_one_zero_without_film():
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(InvalidInput, match="PageSpecification: нет плёнки"):
        _spec(sheet, lamination=Lamination.ONE_ZERO, film_id=None)


def test_production_rejects_die_cut_when_flag_is_false():
    with pytest.raises(
        InvalidInput,
        match="при высечке «Нет» операции высечки нет",
    ):
        _check(die_cut=DieCut(operator_id=DieCutterOperatorID(1)))


def test_production_rejects_missing_die_cut_when_flag_is_true():
    sheet = imposition_test_sheet(200, 300)
    with pytest.raises(
        InvalidInput,
        match="при высечке «Да» нет оператора",
    ):
        _check(
            sheet=sheet,
            specification=_spec(sheet, die_cut=True),
        )


def test_production_imposition_count_matches_direct_imposition():
    sheet = imposition_test_sheet(320, 450)
    edges = Edges(name="", bleeds=5, spacing=11)
    target = Format(name="t", height=100, width=100)
    ops = _page_operations(sheet=sheet)
    spread = Spread.from_format(target, 1)
    direct = Imposition(spread=spread, press_sheet=sheet.id, edges=edges)
    built = Imposition(
        spread=spread,
        press_sheet=ops.press_sheet,
        edges=edges,
    )
    assert built.count(sheet) == direct.count(sheet)