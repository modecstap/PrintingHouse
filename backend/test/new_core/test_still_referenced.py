"""StillReferenced hierarchy vs CatalogIdOccupied."""

from __future__ import annotations

import pytest

from backend.new_core.chroma import Chroma
from backend.new_core.chroma.repository import ChromaInUse
from backend.new_core.coating import Coating
from backend.new_core.coating.repository import CoatingAlreadyExists, CoatingInUse
from backend.new_core.edges import Edges
from backend.new_core.edges.repository import EdgesInUse
from backend.new_core.equipment.cutter.cutter import CutterID
from backend.new_core.equipment.cutter.repository import CutterInUse
from backend.new_core.equipment.glue_binder.glue_binder import GlueBinderID
from backend.new_core.equipment.glue_binder.repository import GlueBinderInUse
from backend.new_core.equipment.laminator.laminator import LaminatorID
from backend.new_core.equipment.laminator.repository import LaminatorInUse
from backend.new_core.equipment.printer.printer import PrinterID
from backend.new_core.equipment.printer.repository import PrinterInUse
from backend.new_core.equipment.spiral_binder.repository import SpiralBinderInUse
from backend.new_core.equipment.spiral_binder.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder.repository import StapleBinderInUse
from backend.new_core.equipment.staple_binder.staple_binder import StapleBinderID
from backend.new_core.errors import CatalogIdOccupied, StillReferenced
from backend.new_core.format import Format
from backend.new_core.format.repository import FormatInUse
from backend.new_core.materials.film.film import FilmID
from backend.new_core.materials.film.repository import FilmInUse
from backend.new_core.materials.glue.glue import GlueID
from backend.new_core.materials.glue.repository import GlueInUse
from backend.new_core.materials.sheet.sheet import SheetID
from backend.new_core.materials.sheet.repository import SheetInUse
from backend.new_core.materials.spring.repository import SpringInUse
from backend.new_core.materials.spring.spring import SpringID
from backend.new_core.materials.staple.repository import StapleInUse
from backend.new_core.materials.staple.staple import StapleID
from backend.new_core.order import OrderReferenced
from backend.new_core.order.order import OrderID
from backend.new_core.personal.cutter_operator.cutter_operator import CutterOperatorID
from backend.new_core.personal.cutter_operator.repository import CutterOperatorInUse
from backend.new_core.personal.die_cutter_operator.die_cutter_operator import (
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator.repository import DieCutterOperatorInUse
from backend.new_core.personal.glue_operator.glue_operator import GlueOperatorID
from backend.new_core.personal.glue_operator.repository import GlueOperatorInUse
from backend.new_core.personal.laminator_operator.laminator_operator import (
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator.repository import LaminatorOperatorInUse
from backend.new_core.personal.press_operator.press_operator import PressOperatorID
from backend.new_core.personal.press_operator.repository import PressOperatorInUse
from backend.new_core.personal.spiral_operator.repository import SpiralOperatorInUse
from backend.new_core.personal.spiral_operator.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator.repository import StapleOperatorInUse
from backend.new_core.personal.staple_operator.staple_operator import StapleOperatorID
from backend.new_core.values.percent import Percent

__all__ = [
    "test_coating_in_use_is_still_referenced_not_catalog_id_occupied",
    "test_order_referenced_is_still_referenced",
    "test_coating_already_exists_is_catalog_id_occupied_not_still_referenced",
    "test_catalog_in_use_messages",
]


def test_coating_in_use_is_still_referenced_not_catalog_id_occupied() -> None:
    """CoatingInUse maps to StillReferenced, not duplicate-id errors."""
    exc = CoatingInUse(Coating("Матовая"))
    assert isinstance(exc, StillReferenced)
    assert not isinstance(exc, CatalogIdOccupied)


def test_order_referenced_is_still_referenced() -> None:
    """OrderReferenced is a StillReferenced conflict."""
    exc = OrderReferenced(OrderID(7))
    assert isinstance(exc, StillReferenced)


def test_coating_already_exists_is_catalog_id_occupied_not_still_referenced() -> None:
    """Duplicate coating names stay under CatalogIdOccupied."""
    exc = CoatingAlreadyExists(Coating("Матовая"))
    assert isinstance(exc, CatalogIdOccupied)
    assert not isinstance(exc, StillReferenced)


_CHROMA_SAMPLE = Chroma(
    name="2+2",
    cyan=Percent(50),
    magenta=Percent(50),
    yellow=Percent(0),
    black=Percent(0),
)
_EDGES_SAMPLE = Edges(name="wide", bleeds=2, spacing=3)
_FORMAT_SAMPLE = Format("A4", 297, 210)


@pytest.mark.parametrize(
    ("factory", "expected"),
    [
        (
            lambda: CoatingInUse(Coating("Матовая")),
            "delete: покрытие используется, name=Матовая",
        ),
        (
            lambda: FormatInUse(_FORMAT_SAMPLE),
            "delete: формат используется, name=A4, height=297, width=210",
        ),
        (
            lambda: ChromaInUse(_CHROMA_SAMPLE),
            "delete: хрома используется, name=2+2, C=50, M=50, Y=0, K=0",
        ),
        (
            lambda: EdgesInUse(_EDGES_SAMPLE),
            "delete: вылеты используются, name=wide, bleeds=2, spacing=3",
        ),
        (lambda: FilmInUse(FilmID(1)), "delete: плёнка используется, id=1"),
        (lambda: SheetInUse(SheetID(1)), "delete: лист используется, id=1"),
        (lambda: SpringInUse(SpringID(1)), "delete: пружина используется, id=1"),
        (lambda: StapleInUse(StapleID(1)), "delete: скоба используется, id=1"),
        (lambda: GlueInUse(GlueID(1)), "delete: клей используется, id=1"),
        (lambda: PrinterInUse(PrinterID(1)), "delete: принтер используется, id=1"),
        (
            lambda: LaminatorInUse(LaminatorID(1)),
            "delete: ламинатор используется, id=1",
        ),
        (lambda: CutterInUse(CutterID(1)), "delete: резак используется, id=1"),
        (
            lambda: GlueBinderInUse(GlueBinderID(1)),
            "delete: клеевая машина используется, id=1",
        ),
        (
            lambda: SpiralBinderInUse(SpiralBinderID(1)),
            "delete: брошюровщик используется, id=1",
        ),
        (
            lambda: StapleBinderInUse(StapleBinderID(1)),
            "delete: скобосшиватель используется, id=1",
        ),
        (
            lambda: PressOperatorInUse(PressOperatorID(1)),
            "delete: оператор печати используется, id=1",
        ),
        (
            lambda: LaminatorOperatorInUse(LaminatorOperatorID(1)),
            "delete: оператор ламинации используется, id=1",
        ),
        (
            lambda: CutterOperatorInUse(CutterOperatorID(1)),
            "delete: оператор резки используется, id=1",
        ),
        (
            lambda: DieCutterOperatorInUse(DieCutterOperatorID(1)),
            "delete: оператор вырубки используется, id=1",
        ),
        (
            lambda: GlueOperatorInUse(GlueOperatorID(1)),
            "delete: оператор клея используется, id=1",
        ),
        (
            lambda: SpiralOperatorInUse(SpiralOperatorID(1)),
            "delete: оператор пружины используется, id=1",
        ),
        (
            lambda: StapleOperatorInUse(StapleOperatorID(1)),
            "delete: оператор скобы используется, id=1",
        ),
        (
            lambda: OrderReferenced(OrderID(7)),
            "delete: заказ указан в эталоне, id=7",
        ),
    ],
)
def test_catalog_in_use_messages(factory: object, expected: str) -> None:
    """Each catalog in-use error is StillReferenced with the planned message."""
    exc = factory()  # type: ignore[operator]
    assert isinstance(exc, StillReferenced)
    assert str(exc) == expected