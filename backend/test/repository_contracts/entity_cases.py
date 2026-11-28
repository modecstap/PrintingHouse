"""Frozen entity samples and repo factories for EntityRepository contracts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, TypeVar

import pytest
from sqlalchemy.orm import Session

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter_repository import (
    CutterIdOccupied,
    CutterNotFound,
)
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator_repository import (
    LaminatorIdOccupied,
    LaminatorNotFound,
)
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer_repository import (
    PrinterIdOccupied,
    PrinterNotFound,
)
from backend.new_core.format import Format
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.materials.film_repository import FilmIdOccupied, FilmNotFound
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet_repository import SheetIdOccupied, SheetNotFound
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringID,
    StripSpring,
)
from backend.new_core.materials.spring_repository import SpringIdOccupied, SpringNotFound
from backend.new_core.personal.cutter_operator import CutterOperator, CutterOperatorID
from backend.new_core.personal.cutter_operator_repository import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator_repository import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator_repository import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound,
)
from backend.new_core.personal.press_operator import PressOperator, PressOperatorID
from backend.new_core.personal.press_operator_repository import (
    PressOperatorIdOccupied,
    PressOperatorNotFound,
)
from backend.new_core.values.money import Money
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.personal.cutter_operator_repository import (
    SqlCutterOperatorRepository,
)
from backend.storage.personal.die_cutter_operator_repository import (
    SqlDieCutterOperatorRepository,
)
from backend.storage.personal.laminator_operator_repository import (
    SqlLaminatorOperatorRepository,
)
from backend.storage.personal.press_operator_repository import SqlPressOperatorRepository
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterOperatorRepository,
    InMemoryCutterRepository,
    InMemoryDieCutterOperatorRepository,
    InMemoryFilmRepository,
    InMemoryLaminatorOperatorRepository,
    InMemoryLaminatorRepository,
    InMemoryPressOperatorRepository,
    InMemoryPrinterRepository,
    InMemorySheetRepository,
    InMemorySpringRepository,
)
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.storage.helpers import sample_printer, sequential_printer_prices

EntityT = TypeVar("EntityT")
IdT = TypeVar("IdT")

BackendKind = Literal["in_memory", "sql"]

__all__ = [
    "BackendKind",
    "ENTITY_CASES",
    "EntityCase",
]

_MISSING = 404


@dataclass(frozen=True, slots=True)
class EntityCase[EntityT, IdT]:
    """Samples and factories for one entity catalog contract."""

    id: str
    occupied_error: type[BaseException]
    not_found_error: type[BaseException]
    id_type: type[IdT]
    first: EntityT
    second: EntityT
    updated_first: EntityT
    missing_id: IdT
    missing_entity: EntityT
    _in_memory_factory: Callable[[], object]
    _sql_factory: Callable[[Session], object]

    def open(
        self,
        kind: BackendKind,
        request: pytest.FixtureRequest,
    ) -> object:
        """Returns an empty in-memory repo or a commit-wrapped SQL repo.

        :param kind: ``in_memory`` or ``sql``.
        :param request: pytest request for lazy ``db_session``.

        :return: repository implementing the entity protocol.
        """
        if kind == "in_memory":
            return self._in_memory_factory()
        session: Session = request.getfixturevalue("db_session")
        inner = self._sql_factory(session)
        return CommitAfterMutation(inner, session)


def _printer_case() -> EntityCase[Printer, PrinterID]:
    first = sample_printer(2, "printer-two")
    second = sample_printer(1, "printer-one")
    updated_first = Printer(
        id=PrinterID(2),
        name="printer-two-renamed",
        prices=PrinterPrices(
            startup=Money(Decimal("10")),
            cyan=Money(Decimal("20")),
            magenta=Money(Decimal("30")),
            yellow=Money(Decimal("40")),
            black=Money(Decimal("50")),
        ),
    )
    missing_entity = Printer(
        id=PrinterID(_MISSING),
        name="missing",
        prices=sequential_printer_prices(),
    )
    return EntityCase(
        id="printer",
        occupied_error=PrinterIdOccupied,
        not_found_error=PrinterNotFound,
        id_type=PrinterID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=PrinterID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryPrinterRepository,
        _sql_factory=SqlPrinterRepository,
    )


def _laminator_case() -> EntityCase[Laminator, LaminatorID]:
    first = Laminator(
        id=LaminatorID(2),
        name="laminator-two",
        startup=Money(Decimal("12")),
    )
    second = Laminator(
        id=LaminatorID(1),
        name="laminator-one",
        startup=Money(Decimal("10")),
    )
    updated_first = Laminator(
        id=LaminatorID(2),
        name="laminator-two-renamed",
        startup=Money(Decimal("15")),
    )
    missing_entity = Laminator(
        id=LaminatorID(_MISSING),
        name="missing",
        startup=Money(Decimal("1")),
    )
    return EntityCase(
        id="laminator",
        occupied_error=LaminatorIdOccupied,
        not_found_error=LaminatorNotFound,
        id_type=LaminatorID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=LaminatorID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryLaminatorRepository,
        _sql_factory=SqlLaminatorRepository,
    )


def _cutter_case() -> EntityCase[Cutter, CutterID]:
    first = Cutter(id=CutterID(2), name="cutter-two", max_stack=200)
    second = Cutter(id=CutterID(1), name="cutter-one", max_stack=150)
    updated_first = Cutter(id=CutterID(2), name="cutter-two-renamed", max_stack=220)
    missing_entity = Cutter(id=CutterID(_MISSING), name="missing", max_stack=100)
    return EntityCase(
        id="cutter",
        occupied_error=CutterIdOccupied,
        not_found_error=CutterNotFound,
        id_type=CutterID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=CutterID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryCutterRepository,
        _sql_factory=SqlCutterRepository,
    )


def _press_operator_case() -> EntityCase[PressOperator, PressOperatorID]:
    first = PressOperator(
        id=PressOperatorID(2),
        name="press-two",
        salary_by_operation=Money(Decimal("6")),
    )
    second = PressOperator(
        id=PressOperatorID(1),
        name="press-one",
        salary_by_operation=Money(Decimal("5")),
    )
    updated_first = PressOperator(
        id=PressOperatorID(2),
        name="press-two-renamed",
        salary_by_operation=Money(Decimal("8")),
    )
    missing_entity = PressOperator(
        id=PressOperatorID(_MISSING),
        name="missing",
        salary_by_operation=Money(Decimal("1")),
    )
    return EntityCase(
        id="press-operator",
        occupied_error=PressOperatorIdOccupied,
        not_found_error=PressOperatorNotFound,
        id_type=PressOperatorID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=PressOperatorID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryPressOperatorRepository,
        _sql_factory=SqlPressOperatorRepository,
    )


def _laminator_operator_case() -> EntityCase[LaminatorOperator, LaminatorOperatorID]:
    first = LaminatorOperator(
        id=LaminatorOperatorID(2),
        name="lam-op-two",
        salary_by_operation=Money(Decimal("5")),
    )
    second = LaminatorOperator(
        id=LaminatorOperatorID(1),
        name="lam-op-one",
        salary_by_operation=Money(Decimal("4")),
    )
    updated_first = LaminatorOperator(
        id=LaminatorOperatorID(2),
        name="lam-op-two-renamed",
        salary_by_operation=Money(Decimal("6")),
    )
    missing_entity = LaminatorOperator(
        id=LaminatorOperatorID(_MISSING),
        name="missing",
        salary_by_operation=Money(Decimal("1")),
    )
    return EntityCase(
        id="laminator-operator",
        occupied_error=LaminatorOperatorIdOccupied,
        not_found_error=LaminatorOperatorNotFound,
        id_type=LaminatorOperatorID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=LaminatorOperatorID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryLaminatorOperatorRepository,
        _sql_factory=SqlLaminatorOperatorRepository,
    )


def _cutter_operator_case() -> EntityCase[CutterOperator, CutterOperatorID]:
    first = CutterOperator(
        id=CutterOperatorID(2),
        name="cut-op-two",
        salary_by_operation=Money(Decimal("8")),
    )
    second = CutterOperator(
        id=CutterOperatorID(1),
        name="cut-op-one",
        salary_by_operation=Money(Decimal("7")),
    )
    updated_first = CutterOperator(
        id=CutterOperatorID(2),
        name="cut-op-two-renamed",
        salary_by_operation=Money(Decimal("9")),
    )
    missing_entity = CutterOperator(
        id=CutterOperatorID(_MISSING),
        name="missing",
        salary_by_operation=Money(Decimal("1")),
    )
    return EntityCase(
        id="cutter-operator",
        occupied_error=CutterOperatorIdOccupied,
        not_found_error=CutterOperatorNotFound,
        id_type=CutterOperatorID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=CutterOperatorID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryCutterOperatorRepository,
        _sql_factory=SqlCutterOperatorRepository,
    )


def _die_cutter_operator_case() -> EntityCase[
    DieCutterOperator,
    DieCutterOperatorID,
]:
    first = DieCutterOperator(
        id=DieCutterOperatorID(2),
        name="die-op-two",
        salary_by_operation=Money(Decimal("9")),
    )
    second = DieCutterOperator(
        id=DieCutterOperatorID(1),
        name="die-op-one",
        salary_by_operation=Money(Decimal("8")),
    )
    updated_first = DieCutterOperator(
        id=DieCutterOperatorID(2),
        name="die-op-two-renamed",
        salary_by_operation=Money(Decimal("10")),
    )
    missing_entity = DieCutterOperator(
        id=DieCutterOperatorID(_MISSING),
        name="missing",
        salary_by_operation=Money(Decimal("1")),
    )
    return EntityCase(
        id="die-cutter-operator",
        occupied_error=DieCutterOperatorIdOccupied,
        not_found_error=DieCutterOperatorNotFound,
        id_type=DieCutterOperatorID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=DieCutterOperatorID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryDieCutterOperatorRepository,
        _sql_factory=SqlDieCutterOperatorRepository,
    )


def _sheet_case() -> EntityCase[Sheet, SheetID]:
    fractional_paper = Paper(
        density=PaperDensity(100),
        thickness=Decimal("0.15"),
        type=PaperType("contract"),
        price_per_kilo=Money(Decimal("10")),
    )
    whole_paper = Paper(
        density=PaperDensity(80),
        thickness=Decimal("1"),
        type=PaperType("contract-2"),
        price_per_kilo=Money(Decimal("8")),
    )
    fmt_a4 = Format(name="A4", height=297, width=210)
    fmt_a3 = Format(name="A3", height=420, width=297)
    first = Sheet(id=SheetID(2), paper=fractional_paper, format=fmt_a4)
    second = Sheet(id=SheetID(1), paper=whole_paper, format=fmt_a3)
    updated_first = Sheet(
        id=SheetID(2),
        paper=Paper(
            density=PaperDensity(120),
            thickness=Decimal("0.15"),
            type=PaperType("contract-updated"),
            price_per_kilo=Money(Decimal("11")),
        ),
        format=Format(name="B4", height=353, width=250),
    )
    missing_entity = Sheet(
        id=SheetID(_MISSING),
        paper=fractional_paper,
        format=fmt_a4,
    )
    return EntityCase(
        id="sheet",
        occupied_error=SheetIdOccupied,
        not_found_error=SheetNotFound,
        id_type=SheetID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=SheetID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemorySheetRepository,
        _sql_factory=SqlSheetRepository,
    )


def _film_case() -> EntityCase[Film, FilmID]:
    first = Film(
        id=FilmID(2),
        name="film-two",
        price=Money(Decimal("1.25")),
        density=FilmDensity(50),
    )
    second = Film(
        id=FilmID(1),
        name="film-one",
        price=Money(Decimal("1.00")),
        density=FilmDensity(40),
    )
    updated_first = Film(
        id=FilmID(2),
        name="film-two-renamed",
        price=Money(Decimal("2.00")),
        density=FilmDensity(60),
    )
    missing_entity = Film(
        id=FilmID(_MISSING),
        name="missing",
        price=Money(Decimal("1")),
        density=FilmDensity(30),
    )
    return EntityCase(
        id="film",
        occupied_error=FilmIdOccupied,
        not_found_error=FilmNotFound,
        id_type=FilmID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=FilmID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemoryFilmRepository,
        _sql_factory=SqlFilmRepository,
    )


def _spring_case() -> EntityCase[BobbinSpring | StripSpring, SpringID]:
    first = BobbinSpring(
        id=SpringID(2),
        name="bobbin-two",
        price=Money(Decimal("100")),
    )
    second = StripSpring(
        id=SpringID(1),
        name="strip-one",
        price=Money(Decimal("40")),
        length=500,
    )
    updated_first = BobbinSpring(
        id=SpringID(2),
        name="bobbin-two-renamed",
        price=Money(Decimal("110")),
    )
    missing_entity = BobbinSpring(
        id=SpringID(_MISSING),
        name="missing",
        price=Money(Decimal("1")),
    )
    return EntityCase(
        id="spring",
        occupied_error=SpringIdOccupied,
        not_found_error=SpringNotFound,
        id_type=SpringID,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=SpringID(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=InMemorySpringRepository,
        _sql_factory=SqlSpringRepository,
    )


ENTITY_CASES: tuple[EntityCase[object, object], ...] = (
    _printer_case(),
    _laminator_case(),
    _cutter_case(),
    _press_operator_case(),
    _laminator_operator_case(),
    _cutter_operator_case(),
    _die_cutter_operator_case(),
    _sheet_case(),
    _film_case(),
    _spring_case(),
)