"""Frozen entity samples and repo factories for EntityRepository contracts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal, TypeVar

import pytest
from sqlalchemy.orm import Session

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter_repository import CutterIdOccupied, CutterNotFound
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator_repository import LaminatorIdOccupied, LaminatorNotFound
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer_repository import PrinterIdOccupied, PrinterNotFound
from backend.new_core.format import Format
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.materials.film_repository import FilmIdOccupied, FilmNotFound
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet_repository import SheetIdOccupied, SheetNotFound
from backend.new_core.materials.spring import BobbinSpring, SpringID, StripSpring
from backend.new_core.materials.spring_repository import SpringIdOccupied, SpringNotFound
from backend.new_core.personal.cutter_operator import CutterOperator, CutterOperatorID
from backend.new_core.personal.cutter_operator_repository import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound,
)
from backend.new_core.personal.die_cutter_operator import DieCutterOperator, DieCutterOperatorID
from backend.new_core.personal.die_cutter_operator_repository import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound,
)
from backend.new_core.personal.laminator_operator import LaminatorOperator, LaminatorOperatorID
from backend.new_core.personal.laminator_operator_repository import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound,
)
from backend.new_core.personal.press_operator import PressOperator, PressOperatorID
from backend.new_core.personal.press_operator_repository import PressOperatorIdOccupied, PressOperatorNotFound
from backend.new_core.values.money import Money
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.personal.cutter_operator_repository import SqlCutterOperatorRepository
from backend.storage.personal.die_cutter_operator_repository import SqlDieCutterOperatorRepository
from backend.storage.personal.laminator_operator_repository import SqlLaminatorOperatorRepository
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

__all__ = ["BackendKind", "ENTITY_CASES", "EntityCase"]

_MISSING = 404


def _m(amount: str) -> Money:
    return Money(Decimal(amount))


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

    def open(self, kind: BackendKind, request: pytest.FixtureRequest) -> object:
        """Returns in-memory or commit-wrapped SQL repo; :param kind: backend; :param request: for ``db_session``."""
        if kind == "in_memory":
            return self._in_memory_factory()
        session: Session = request.getfixturevalue("db_session")
        return CommitAfterMutation(self._sql_factory(session), session)


def _case(
    case_id: str,
    occupied_error: type[BaseException],
    not_found_error: type[BaseException],
    id_type: type[IdT],
    first: EntityT,
    second: EntityT,
    updated_first: EntityT,
    missing_entity: EntityT,
    in_memory_factory: Callable[[], object],
    sql_factory: Callable[[Session], object],
) -> EntityCase[EntityT, IdT]:
    return EntityCase(
        id=case_id,
        occupied_error=occupied_error,
        not_found_error=not_found_error,
        id_type=id_type,
        first=first,
        second=second,
        updated_first=updated_first,
        missing_id=id_type(_MISSING),
        missing_entity=missing_entity,
        _in_memory_factory=in_memory_factory,
        _sql_factory=sql_factory,
    )


def _salary_operator_case(
    case_id: str,
    cls: type[Any],
    id_cls: type[Any],
    occupied: type[BaseException],
    not_found: type[BaseException],
    in_mem: Callable[[], object],
    sql: Callable[[Session], object],
    stem: str,
    sal2: str,
    sal1: str,
    sal_upd: str,
) -> EntityCase[Any, Any]:
    return _case(
        case_id,
        occupied,
        not_found,
        id_cls,
        cls(id=id_cls(2), name=f"{stem}-two", salary_by_operation=_m(sal2)),
        cls(id=id_cls(1), name=f"{stem}-one", salary_by_operation=_m(sal1)),
        cls(id=id_cls(2), name=f"{stem}-two-renamed", salary_by_operation=_m(sal_upd)),
        cls(id=id_cls(_MISSING), name="missing", salary_by_operation=_m("1")),
        in_mem,
        sql,
    )


def _printer_case() -> EntityCase[Printer, PrinterID]:
    first, second = sample_printer(2, "printer-two"), sample_printer(1, "printer-one")
    return _case(
        "printer",
        PrinterIdOccupied,
        PrinterNotFound,
        PrinterID,
        first,
        second,
        Printer(
            id=PrinterID(2),
            name="printer-two-renamed",
            prices=PrinterPrices(
                startup=_m("10"),
                cyan=_m("20"),
                magenta=_m("30"),
                yellow=_m("40"),
                black=_m("50"),
            ),
        ),
        Printer(id=PrinterID(_MISSING), name="missing", prices=sequential_printer_prices()),
        InMemoryPrinterRepository,
        SqlPrinterRepository,
    )


ENTITY_CASES: tuple[EntityCase[Any, Any], ...] = (
    _printer_case(),
    _case(
        "laminator",
        LaminatorIdOccupied,
        LaminatorNotFound,
        LaminatorID,
        Laminator(LaminatorID(2), "laminator-two", _m("12")),
        Laminator(LaminatorID(1), "laminator-one", _m("10")),
        Laminator(LaminatorID(2), "laminator-two-renamed", _m("15")),
        Laminator(LaminatorID(_MISSING), "missing", _m("1")),
        InMemoryLaminatorRepository,
        SqlLaminatorRepository,
    ),
    _case(
        "cutter",
        CutterIdOccupied,
        CutterNotFound,
        CutterID,
        Cutter(CutterID(2), "cutter-two", 200),
        Cutter(CutterID(1), "cutter-one", 150),
        Cutter(CutterID(2), "cutter-two-renamed", 220),
        Cutter(CutterID(_MISSING), "missing", 100),
        InMemoryCutterRepository,
        SqlCutterRepository,
    ),
    _salary_operator_case(
        "press-operator",
        PressOperator,
        PressOperatorID,
        PressOperatorIdOccupied,
        PressOperatorNotFound,
        InMemoryPressOperatorRepository,
        SqlPressOperatorRepository,
        "press",
        "6",
        "5",
        "8",
    ),
    _salary_operator_case(
        "laminator-operator",
        LaminatorOperator,
        LaminatorOperatorID,
        LaminatorOperatorIdOccupied,
        LaminatorOperatorNotFound,
        InMemoryLaminatorOperatorRepository,
        SqlLaminatorOperatorRepository,
        "lam-op",
        "5",
        "4",
        "6",
    ),
    _salary_operator_case(
        "cutter-operator",
        CutterOperator,
        CutterOperatorID,
        CutterOperatorIdOccupied,
        CutterOperatorNotFound,
        InMemoryCutterOperatorRepository,
        SqlCutterOperatorRepository,
        "cut-op",
        "8",
        "7",
        "9",
    ),
    _salary_operator_case(
        "die-cutter-operator",
        DieCutterOperator,
        DieCutterOperatorID,
        DieCutterOperatorIdOccupied,
        DieCutterOperatorNotFound,
        InMemoryDieCutterOperatorRepository,
        SqlDieCutterOperatorRepository,
        "die-op",
        "9",
        "8",
        "10",
    ),
    _case(
        "sheet",
        SheetIdOccupied,
        SheetNotFound,
        SheetID,
        Sheet(
            SheetID(2),
            Paper(PaperDensity(100), Decimal("0.15"), PaperType("contract"), _m("10")),
            Format("A4", 297, 210),
        ),
        Sheet(
            SheetID(1),
            Paper(PaperDensity(80), Decimal(1), PaperType("contract-2"), _m("8")),
            Format("A3", 420, 297),
        ),
        Sheet(
            SheetID(2),
            Paper(PaperDensity(120), Decimal("0.15"), PaperType("contract-updated"), _m("11")),
            Format("B4", 353, 250),
        ),
        Sheet(
            SheetID(_MISSING),
            Paper(PaperDensity(100), Decimal("0.15"), PaperType("contract"), _m("10")),
            Format("A4", 297, 210),
        ),
        InMemorySheetRepository,
        SqlSheetRepository,
    ),
    _case(
        "film",
        FilmIdOccupied,
        FilmNotFound,
        FilmID,
        Film(FilmID(2), "film-two", _m("1.25"), FilmDensity(50)),
        Film(FilmID(1), "film-one", _m("1"), FilmDensity(40)),
        Film(FilmID(2), "film-two-renamed", _m("2"), FilmDensity(60)),
        Film(FilmID(_MISSING), "missing", _m("1"), FilmDensity(30)),
        InMemoryFilmRepository,
        SqlFilmRepository,
    ),
    _case(
        "spring",
        SpringIdOccupied,
        SpringNotFound,
        SpringID,
        BobbinSpring(SpringID(2), "bobbin-two", _m("100")),
        StripSpring(SpringID(1), "strip-one", _m("40"), 500),
        BobbinSpring(SpringID(2), "bobbin-two-renamed", _m("110")),
        BobbinSpring(SpringID(_MISSING), "missing", _m("1")),
        InMemorySpringRepository,
        SqlSpringRepository,
    ),
)