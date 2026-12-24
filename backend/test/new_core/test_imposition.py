"""An imposition counts targets on a press sheet and the cuts between them."""

from decimal import Decimal

from backend.new_core.values.money import Money
from backend.new_core.materials.sheet import SheetID
from backend.new_core.edges import Edges
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition
from backend.new_core.imposition.factory import ImpositionFactory
from backend.new_core.materials import Paper
from backend.new_core.materials.sheet import Sheet
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.imposition import Spread
from backend.new_core.errors import InvalidInput

import pytest


__all__ = [
    "imposition_test_sheet",
    "test_imposition_counts_six_and_cuts_ten_on_the_straight_grid",
    "test_imposition_counts_twelve_and_cuts_fourteen_on_the_turned_grid",
    "test_imposition_counts_six_and_cuts_ten_with_bleeds_and_spacing",
    "test_imposition_page_on_count_multiplies_cells_by_spread_sheets",
    "test_for_sheet_rejects_layout_when_nothing_fits",
]

def imposition_test_sheet(
    width: int,
    height: int,
    *,
    sheet_id: SheetID | None = None,
) -> Sheet:
    """Handles imposition test sheet.

    :param width: the width.
    :param height: the height.
    :param sheet_id: id of the sheet.

    :return: the Sheet result.
    """
    return Sheet(
        id=sheet_id or SheetID(1),
        paper=Paper(
            density=PaperDensity(60),
            thickness=Decimal(1),
            type=PaperType("sheet"),
            price_per_kilo=Money(Decimal(0)),
        ),
        format=Format(name="sheet", height=height, width=width),
    )


def test_imposition_counts_six_and_cuts_ten_on_the_straight_grid():
    """A 10 by 20 target on a 30 by 40 press sheet fits 6 and needs 10 cuts."""
    press_sheet = imposition_test_sheet(30, 40)
    imposition = Imposition(
        spread=Spread(
            name="t",
            height=20,
            width=10,
            sheet_count=1,
        ),
        press_sheet=press_sheet.id,
        edges=Edges(name="нет", bleeds=0, spacing=0),
    )

    assert imposition.count(press_sheet) == 6
    assert imposition.cuts(press_sheet) == 10


def test_imposition_counts_twelve_and_cuts_fourteen_on_the_turned_grid():
    """A 10 by 20 target on a 60 by 40 press sheet fits 12 and needs 14 cuts."""
    press_sheet = imposition_test_sheet(60, 40)
    imposition = Imposition(
        spread=Spread(
            name="t",
            height=20,
            width=10,
            sheet_count=1,
        ),
        press_sheet=press_sheet.id,
        edges=Edges(name="нет", bleeds=0, spacing=0),
    )

    assert imposition.count(press_sheet) == 12
    assert imposition.cuts(press_sheet) == 14


def test_imposition_counts_six_and_cuts_ten_with_bleeds_and_spacing():
    """A 100 by 100 target, bleeds 5, on a 320 by 450 sheet with spacing 11.

    It fits 6 and needs 10 cuts.
    """
    press_sheet = imposition_test_sheet(320, 450)
    imposition = Imposition(
        spread=Spread(
            name="t",
            height=100,
            width=100,
            sheet_count=1,
        ),
        press_sheet=press_sheet.id,
        edges=Edges(name="t", bleeds=5, spacing=11),
    )

    assert imposition.count(press_sheet) == 6
    assert imposition.cuts(press_sheet) == 10


def test_imposition_page_on_count_multiplies_cells_by_spread_sheets():
    """A 20 by 20 cell on a 40 by 40 sheet fits 4; two sheets per cell yield 8."""
    press_sheet = imposition_test_sheet(40, 40)
    imposition = Imposition(
        spread=Spread(
            name="t",
            height=20,
            width=20,
            sheet_count=2,
        ),
        press_sheet=press_sheet.id,
        edges=Edges(name="нет", bleeds=0, spacing=0),
    )

    assert imposition.count(press_sheet) == 4
    assert imposition.page_on_count(press_sheet) == 8
    assert imposition.cuts(press_sheet) == 8


def test_for_sheet_rejects_layout_when_nothing_fits():
    """Birth path rejects a spread that fits no targets on the sheet."""
    press_sheet = imposition_test_sheet(50, 50)
    spread = Spread(name="t", height=100, width=100, sheet_count=1)
    edges = Edges(name="нет", bleeds=0, spacing=0)
    with pytest.raises(InvalidInput, match="влезает 0 целевых"):
        ImpositionFactory.for_sheet(press_sheet, spread, edges)