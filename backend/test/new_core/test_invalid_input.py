"""Constructors reject a measure that is below its allowed minimum."""

import re
from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import SheetID
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.new_core.order.order import OrderID
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT
from backend.new_core.values.money import Money
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition
from backend.new_core.imposition.factory import ImpositionFactory
from backend.new_core.equipment.cutter import CutterFactory
from backend.new_core.materials import Paper
from backend.test.new_core.in_memory_repositories import InMemoryCutterRepository
from backend.new_core.operations.print import Print
from backend.new_core.order.order import Order, require_order_count
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.base_markup.base_markups import BaseMarkups
from backend.new_core.product import AdditionalWork, PageSpecification, Product
from backend.new_core.values import Percent
from backend.new_core.product import Lamination
from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.imposition import Spread
from backend.test.new_core.test_imposition import imposition_test_sheet
from backend.test.new_core.test_print_run import build_worked_run

__all__ = [
    "test_imposition_rejects_count_when_nothing_fits",
    "test_product_rejects_empty_blocks",
    "test_product_rejects_duplicate_page_specification",
    "test_paper_rejects_thickness_with_more_than_two_decimal_places",
    "test_cutter_rejects_a_stack_height_of_zero",
    "test_negative_measure_is_rejected",
    "test_every_invalid_field_is_reported",
    "test_negative_id_is_rejected",
    "test_additional_work_rejects_empty_name",
    "test_catalog_value_rejects_empty_name",
    "test_product_pages_are_read_only_after_construct",
    "test_base_markups_rejects_non_percent_slots",
]

_ZERO_CELL = (
    "Imposition: сторона ячейки равна 0, "
    "ширина ячейки=0 мм, высота ячейки=10 мм"
)


_FITTING_SHEET = imposition_test_sheet(200, 300)


def _cutter_factory() -> CutterFactory:
    return CutterFactory(InMemoryCutterRepository())


def _fitting_imposition() -> Imposition:
    """Handles fitting imposition.

    :return: the Imposition result.
    """
    return Imposition(
        spread=Spread(
            name="t",
            height=100,
            width=100,
            sheet_count=1,
        ),
        press_sheet=_FITTING_SHEET.id,
        edges=Edges(name="нет", bleeds=0, spacing=0),
    )


def _fitting_spec() -> PageSpecification:
    """Handles fitting spec.

    :return: the PageSpecification result.
    """
    imposition = _fitting_imposition()
    return PageSpecification(
        target=Format(
            name=imposition.spread.name,
            height=imposition.spread.height,
            width=imposition.spread.width,
        ),
        paper_type=_FITTING_SHEET.paper.type,
        paper_density=_FITTING_SHEET.paper.density,
        chroma=Chroma(
            name="0+0",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
        lamination=Lamination.DONT,
        film_id=None,
        die_cut=False,
        edges=imposition.edges,
    )


def _fitting_print() -> Print:
    """Handles fitting print.

    :return: the Print result.
    """
    imposition = _fitting_imposition()
    return Print(
        printer_id=PrinterID(1),
        operator_id=PressOperatorID(1),
        sheet=_FITTING_SHEET.id,
    )


def _rejects(message: str, call: object) -> None:
    """Handles rejects.

    :param message: the message.
    :param call: the call.
    """
    with pytest.raises(InvalidInput, match=f"^{re.escape(message)}$"):
        call()


def test_imposition_rejects_count_when_nothing_fits():
    """A 100 by 100 target on a 50 by 50 press sheet

    is rejected at construction.
    """
    message = "Imposition: на печатный лист влезает 0 целевых листов"

    def _build() -> None:
        """Handles build.
        """
        press_sheet = imposition_test_sheet(50, 50)
        spread = Spread(
            name="t",
            height=100,
            width=100,
            sheet_count=1,
        )
        ImpositionFactory.for_sheet(
            press_sheet,
            spread,
            Edges(name="нет", bleeds=0, spacing=0),
        )

    _rejects(message, _build)


def test_product_rejects_empty_blocks():
    """A product with no blocks is rejected at construction."""
    _rejects(
        "Product: нет страниц",
        lambda: Product(
            parts_markup=Percent(0),
            binding_markup=Percent(0),
            pages={},
            operations=(),
        ),
    )


def test_product_rejects_duplicate_page_specification():
    """Two blocks with the same page specification are rejected."""
    _, _, _, _, _, spec = build_worked_run()
    _rejects(
        "Product: спецификация страницы повторяется",
        lambda: Product(
            parts_markup=Percent(0),
            binding_markup=Percent(0),
            pages=[(spec, 1), (spec, 2)],
            operations=(),
        ),
    )


def test_product_pages_are_read_only_after_construct():
    """Page counts cannot be changed after a valid product is built."""
    _, _, _, _, _, spec = build_worked_run()
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 3},
        operations=(),
    )
    assert product.pages[spec] == 3
    with pytest.raises(TypeError):
        product.pages[spec] = 4  # type: ignore[index]
    with pytest.raises(FrozenInstanceError):
        product.pages = {spec: 4}  # type: ignore[misc]


def test_paper_rejects_thickness_with_more_than_two_decimal_places():
    """More than two fractional digits in thickness is rejected."""
    _rejects(
        "Paper: толщина бумаги имеет более 2 знаков после запятой, "
        "толщина=0.151 мм",
        lambda: Paper(
            density=PaperDensity(60),
            thickness=Decimal("0.151"),
            type=PaperType("press"),
            price_per_kilo=Money(Decimal(1000)),
        ),
    )


def test_cutter_rejects_a_stack_height_of_zero():
    """A stack height of 0 is rejected."""
    _rejects(
        "cutter: высота стопы равна 0, высота=0 мм",
        lambda: _cutter_factory().new("№ 1", 0),
    )


@pytest.mark.parametrize(
    ("message", "build"),
    [
        pytest.param(
            "Edges: вылеты меньше 0, вылеты=-1 мм",
            lambda: Imposition(
                spread=Spread(
                    name="t",
                    height=10,
                    width=10,
                    sheet_count=1,
                ),
                press_sheet=imposition_test_sheet(30, 40).id,
                edges=Edges(name="t", bleeds=-1, spacing=0),
            ),
            id="bleeds",
        ),
        pytest.param(
            "Edges: поля меньше 0, поля=-1 мм",
            lambda: Imposition(
                spread=Spread(
                    name="t",
                    height=10,
                    width=10,
                    sheet_count=1,
                ),
                press_sheet=imposition_test_sheet(30, 40).id,
                edges=Edges(name="t", bleeds=0, spacing=-1),
            ),
            id="spacing",
        ),
        pytest.param(
            "order: количество меньше 1, количество=-1",
            lambda: require_order_count(-1),
            id="order count",
        ),
        pytest.param(
            "Product: количество меньше 0, количество=-1",
            lambda: Product(
                parts_markup=Percent(0),
        binding_markup=Percent(0),
                pages={_fitting_spec(): -1},
                operations=(),
            ),
            id="page count",
        ),
        pytest.param(
            "cutter: высота стопы меньше 0, высота=-1 мм",
            lambda: _cutter_factory().new("№ 1", -1),
            id="stack",
        ),
        pytest.param(
            "Percent: процент меньше 0, процент=-1",
            lambda: Percent(-1),
            id="percent negative",
        ),
    ],
)
def test_negative_measure_is_rejected(message: str, build: bool):
    """One negative measure is rejected in its constructor with that text.

    :param message: the message.
    :param build: the build.
    """
    _rejects(message, build)


@pytest.mark.parametrize(
    ("message", "build"),
    [
        pytest.param(
            "Paper: толщина бумаги меньше или равна 0, толщина=0 мм",
            lambda: Paper(
                density=PaperDensity(60),
                thickness=Decimal(0),
                type=PaperType("press"),
                price_per_kilo=Money(Decimal(1000)),
            ),
            id="paper",
        ),
        pytest.param(
            (
                "Edges: вылеты меньше 0, вылеты=-1 мм; "
                "поля меньше 0, поля=-1 мм"
            ),
            lambda: Imposition(
                spread=Spread(
                    name="t",
                    height=10,
                    width=10,
                    sheet_count=1,
                ),
                press_sheet=imposition_test_sheet(30, 40).id,
                edges=Edges(name="t", bleeds=-1, spacing=-1),
            ),
            id="imposition",
        ),
    ],
)
def test_every_invalid_field_is_reported(message: str, build: bool):
    """Every invalid field is named in one error.

    :param message: the message.
    :param build: the build.
    """
    _rejects(message, build)


@pytest.mark.parametrize(
    ("message", "build"),
    [
        pytest.param(
            "order id: id меньше 0, id=-1",
            lambda: OrderID(-1),
            id="order id",
        ),
        pytest.param(
            "print run id: id меньше 0, id=-1",
            lambda: PrintRunID(-1),
            id="print run id",
        ),
        pytest.param(
            "cutter id: id меньше 0, id=-1",
            lambda: CutterID(-1),
            id="cutter id",
        ),
        pytest.param(
            "printer id: id меньше 0, id=-1",
            lambda: PrinterID(-1),
            id="printer id",
        ),
        pytest.param(
            "sheet id: id меньше 0, id=-1",
            lambda: SheetID(-1),
            id="sheet id",
        ),
        pytest.param(
            "laminator id: id меньше 0, id=-1",
            lambda: LaminatorID(-1),
            id="laminator id",
        ),
        pytest.param(
            "press operator id: id меньше 0, id=-1",
            lambda: PressOperatorID(-1),
            id="press operator id",
        ),
        pytest.param(
            "laminator operator id: id меньше 0, id=-1",
            lambda: LaminatorOperatorID(-1),
            id="laminator operator id",
        ),
        pytest.param(
            "cutter operator id: id меньше 0, id=-1",
            lambda: CutterOperatorID(-1),
            id="cutter operator id",
        ),
        pytest.param(
            "die cutter operator id: id меньше 0, id=-1",
            lambda: DieCutterOperatorID(-1),
            id="die cutter operator id",
        ),
    ],
)
def test_negative_id_is_rejected(message: str, build: bool):
    """A negative catalog or entity id is rejected at construction.

    :param message: the message.
    :param build: the build.
    """
    _rejects(message, build)


def test_additional_work_rejects_empty_name():
    """Whitespace-only additional-work name is rejected at construction."""
    _rejects(
        "AdditionalWork: название не задано",
        lambda: AdditionalWork(
            name="  ",
            price=Money(0),
            description="",
            markup=Percent(0),
        ),
    )


@pytest.mark.parametrize(
    ("message", "build"),
    [
        pytest.param(
            "Format: название не задано",
            lambda: Format("", 10, 10),
            id="format empty",
        ),
        pytest.param(
            "Format: название не задано",
            lambda: Format("  ", 10, 10),
            id="format whitespace",
        ),
        pytest.param(
            "Edges: название не задано",
            lambda: Edges("", 0, 0),
            id="edges empty",
        ),
        pytest.param(
            "Chroma: название не задано",
            lambda: Chroma(
                name="",
                cyan=Percent(0),
                magenta=Percent(0),
                yellow=Percent(0),
                black=Percent(0),
            ),
            id="chroma empty",
        ),
    ],
)
def test_catalog_value_rejects_empty_name(message: str, build: object) -> None:
    """Format, Edges, and Chroma reject a blank catalog name."""
    _rejects(message, build)


def test_base_markups_rejects_non_percent_slots():
    """Markup slots must be ``Percent`` values, not bare numbers."""
    _rejects(
        "BaseMarkups: parts должен быть Percent, тип=int; "
        "binding должен быть Percent, тип=int; "
        "additional_work должен быть Percent, тип=int",
        lambda: BaseMarkups(1, 2, 3),  # type: ignore[arg-type]
    )
