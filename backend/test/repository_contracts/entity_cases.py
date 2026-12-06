"""Frozen entity samples and repo factories for EntityRepository contracts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal, TypeVar

import pytest
from sqlalchemy.orm import Session

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter import CutterIdOccupied, CutterNotFound
from backend.new_core.equipment.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.glue_binder import GlueBinderIdOccupied, GlueBinderNotFound
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator import LaminatorIdOccupied, LaminatorNotFound
from backend.new_core.equipment.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.spiral_binder import (
    SpiralBinderIdOccupied,
    SpiralBinderNotFound,
)
from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder import (
    StapleBinderIdOccupied,
    StapleBinderNotFound,
)
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer import PrinterIdOccupied, PrinterNotFound
from backend.new_core.coating import Coating, CoatingAlreadyExists
from backend.new_core.format import Format
from backend.new_core.materials.film import FilmID, LaminateKind, RollFilm
from backend.new_core.materials.film import FilmDensity
from backend.new_core.materials.film import FilmIdOccupied, FilmNotFound
from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.glue import GlueIdOccupied, GlueNotFound
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.materials.staple import StapleIdOccupied, StapleNotFound
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet import SheetIdOccupied, SheetNotFound
from backend.new_core.materials.spring import BobbinSpring, SpringID, StripSpring
from backend.new_core.materials.spring import SpringIdOccupied, SpringNotFound
from backend.new_core.personal.cutter_operator import CutterOperator, CutterOperatorID
from backend.new_core.personal.cutter_operator import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound,
)
from backend.new_core.personal.die_cutter_operator import DieCutterOperator, DieCutterOperatorID
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound,
)
from backend.new_core.personal.laminator_operator import LaminatorOperator, LaminatorOperatorID
from backend.new_core.personal.laminator_operator import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound,
)
from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.glue_operator import GlueOperatorIdOccupied, GlueOperatorNotFound
from backend.new_core.personal.press_operator import PressOperator, PressOperatorID
from backend.new_core.personal.press_operator import PressOperatorIdOccupied, PressOperatorNotFound
from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.spiral_operator import (
    SpiralOperatorIdOccupied,
    SpiralOperatorNotFound,
)
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.staple_operator import (
    StapleOperatorIdOccupied,
    StapleOperatorNotFound,
)
from backend.new_core.values.money import Money
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.glue_binder_repository import SqlGlueBinderRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.spiral_binder_repository import SqlSpiralBinderRepository
from backend.storage.equipment.staple_binder_repository import SqlStapleBinderRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.coating.coating_repository import SqlCoatingRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.glue_repository import SqlGlueRepository
from backend.storage.materials.staple_repository import SqlStapleRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.personal.cutter_operator_repository import SqlCutterOperatorRepository
from backend.storage.personal.die_cutter_operator_repository import SqlDieCutterOperatorRepository
from backend.storage.personal.laminator_operator_repository import SqlLaminatorOperatorRepository
from backend.storage.personal.glue_operator_repository import SqlGlueOperatorRepository
from backend.storage.personal.press_operator_repository import SqlPressOperatorRepository
from backend.storage.personal.spiral_operator_repository import SqlSpiralOperatorRepository
from backend.storage.personal.staple_operator_repository import SqlStapleOperatorRepository
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterOperatorRepository,
    InMemoryCutterRepository,
    InMemoryDieCutterOperatorRepository,
    InMemoryFilmRepository,
    InMemoryGlueBinderRepository,
    InMemoryGlueOperatorRepository,
    InMemoryGlueRepository,
    InMemoryLaminatorOperatorRepository,
    InMemoryLaminatorRepository,
    InMemoryPressOperatorRepository,
    InMemoryPrinterRepository,
    InMemorySheetRepository,
    InMemorySpiralBinderRepository,
    InMemorySpiralOperatorRepository,
    InMemorySpringRepository,
    InMemoryStapleBinderRepository,
    InMemoryStapleOperatorRepository,
    InMemoryStapleRepository,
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


_DEFAULT_FILM_COATING = Coating("Матовая")


def _film_sql_repository(session: Session) -> SqlFilmRepository:
    coatings = SqlCoatingRepository(session)
    matte = _DEFAULT_FILM_COATING
    try:
        coatings.new(matte)
    except CoatingAlreadyExists:
        pass
    return SqlFilmRepository(session)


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
        Laminator(LaminatorID(2), "laminator-two", _m("12"), LaminateKind.ROLL),
        Laminator(LaminatorID(1), "laminator-one", _m("10"), LaminateKind.ROLL),
        Laminator(
            LaminatorID(2),
            "laminator-two-renamed",
            _m("15"),
            LaminateKind.ROLL,
        ),
        Laminator(LaminatorID(_MISSING), "missing", _m("1"), LaminateKind.ROLL),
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
        RollFilm(
            FilmID(2),
            "film-two",
            _m("1.25"),
            FilmDensity(50),
            _DEFAULT_FILM_COATING,
        ),
        RollFilm(
            FilmID(1),
            "film-one",
            _m("1"),
            FilmDensity(40),
            _DEFAULT_FILM_COATING,
        ),
        RollFilm(
            FilmID(2),
            "film-two-renamed",
            _m("2"),
            FilmDensity(60),
            _DEFAULT_FILM_COATING,
        ),
        RollFilm(
            FilmID(_MISSING),
            "missing",
            _m("1"),
            FilmDensity(30),
            _DEFAULT_FILM_COATING,
        ),
        InMemoryFilmRepository,
        _film_sql_repository,
    ),
    _case(
        "spring",
        SpringIdOccupied,
        SpringNotFound,
        SpringID,
        BobbinSpring(SpringID(2), "bobbin-two", _m("100"), 9),
        StripSpring(SpringID(1), "strip-one", _m("40"), 500, 9),
        BobbinSpring(SpringID(2), "bobbin-two-renamed", _m("110"), 12),
        BobbinSpring(SpringID(_MISSING), "missing", _m("1"), 9),
        InMemorySpringRepository,
        SqlSpringRepository,
    ),
    _case(
        "staple",
        StapleIdOccupied,
        StapleNotFound,
        StapleID,
        Staple(StapleID(2), "staple-two", _m("12")),
        Staple(StapleID(1), "staple-one", _m("10")),
        Staple(StapleID(2), "staple-two-renamed", _m("15")),
        Staple(StapleID(_MISSING), "missing", _m("1")),
        InMemoryStapleRepository,
        SqlStapleRepository,
    ),
    _case(
        "glue",
        GlueIdOccupied,
        GlueNotFound,
        GlueID,
        Glue(GlueID(2), "glue-two", _m("12")),
        Glue(GlueID(1), "glue-one", _m("10")),
        Glue(GlueID(2), "glue-two-renamed", _m("15")),
        Glue(GlueID(_MISSING), "missing", _m("1")),
        InMemoryGlueRepository,
        SqlGlueRepository,
    ),
    _case(
        "staple-binder",
        StapleBinderIdOccupied,
        StapleBinderNotFound,
        StapleBinderID,
        StapleBinder(StapleBinderID(2), "staple-binder-two", _m("12")),
        StapleBinder(StapleBinderID(1), "staple-binder-one", _m("10")),
        StapleBinder(StapleBinderID(2), "staple-binder-two-renamed", _m("15")),
        StapleBinder(StapleBinderID(_MISSING), "missing", _m("1")),
        InMemoryStapleBinderRepository,
        SqlStapleBinderRepository,
    ),
    _case(
        "glue-binder",
        GlueBinderIdOccupied,
        GlueBinderNotFound,
        GlueBinderID,
        GlueBinder(GlueBinderID(2), "glue-binder-two", _m("12")),
        GlueBinder(GlueBinderID(1), "glue-binder-one", _m("10")),
        GlueBinder(GlueBinderID(2), "glue-binder-two-renamed", _m("15")),
        GlueBinder(GlueBinderID(_MISSING), "missing", _m("1")),
        InMemoryGlueBinderRepository,
        SqlGlueBinderRepository,
    ),
    _case(
        "spiral-binder",
        SpiralBinderIdOccupied,
        SpiralBinderNotFound,
        SpiralBinderID,
        SpiralBinder(SpiralBinderID(2), "spiral-binder-two", _m("12")),
        SpiralBinder(SpiralBinderID(1), "spiral-binder-one", _m("10")),
        SpiralBinder(SpiralBinderID(2), "spiral-binder-two-renamed", _m("15")),
        SpiralBinder(SpiralBinderID(_MISSING), "missing", _m("1")),
        InMemorySpiralBinderRepository,
        SqlSpiralBinderRepository,
    ),
    _salary_operator_case(
        "staple-operator",
        StapleOperator,
        StapleOperatorID,
        StapleOperatorIdOccupied,
        StapleOperatorNotFound,
        InMemoryStapleOperatorRepository,
        SqlStapleOperatorRepository,
        "staple-op",
        "6",
        "5",
        "8",
    ),
    _salary_operator_case(
        "glue-operator",
        GlueOperator,
        GlueOperatorID,
        GlueOperatorIdOccupied,
        GlueOperatorNotFound,
        InMemoryGlueOperatorRepository,
        SqlGlueOperatorRepository,
        "glue-op",
        "6",
        "5",
        "8",
    ),
    _salary_operator_case(
        "spiral-operator",
        SpiralOperator,
        SpiralOperatorID,
        SpiralOperatorIdOccupied,
        SpiralOperatorNotFound,
        InMemorySpiralOperatorRepository,
        SqlSpiralOperatorRepository,
        "spiral-op",
        "6",
        "5",
        "8",
    ),
)