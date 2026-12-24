"""Shared HTTP client builder and catalog fakes for catalog route tests."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.chroma import Chroma
from backend.new_core.coating.coating import Coating
from backend.new_core.edges import Edges
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterNotFound, PrinterPrices
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    Film,
    FilmDensity,
    FilmID,
    FilmNotFound,
    LaminateKind,
)
from backend.new_core.materials.sheet import SheetNotFound
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    SpringNotFound,
    StripSpring,
)
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
    PressOperatorNotFound,
)
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.values.money import Money
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase

__all__ = [
    "catalog_http_client",
    "value_catalog_http_client",
    "FakeFormatCatalog",
    "FakeEdgesCatalog",
    "FakeChromaCatalog",
    "FakeCoatingCatalog",
    "FakeFilmCatalog",
    "FakeSheetCatalog",
    "FakeSpringCatalog",
    "FakeStapleCatalog",
    "FakePrinterCatalog",
    "FakeLaminatorCatalog",
    "FakeStapleBinderCatalog",
    "FakePressOperatorCatalog",
    "FakeStapleOperatorCatalog",
]

_CATALOG_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


def catalog_http_client(
    overrides: dict[Any, Callable[[], Any]],
) -> tuple[TestClient, dict[str, str]]:
    """Build a test app with dependency overrides and bearer auth headers.

    :param overrides: FastAPI dependency override mapping applied before auth deps.

    :return: Test client and ``Authorization`` headers for user ``tester``.
    """
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_CATALOG_AUTH, _DummyDatabase())
    for key, factory in overrides.items():
        app.dependency_overrides[key] = factory
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _CATALOG_AUTH
    token = create_access_token("tester", _CATALOG_AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def value_catalog_http_client(
    fake: object,
    catalog_dep: Any,
) -> tuple[TestClient, dict[str, str]]:
    """Like :func:`catalog_http_client` with a single catalog override.

    :param fake: catalog instance injected into ``catalog_dep``.
    :param catalog_dep: ``get_*_catalog`` dependency.

    :return: Test client and bearer headers.
    """
    return catalog_http_client({catalog_dep: lambda: fake})


@dataclass
class FakeValueCatalog[ValueT]:
    """Shared list/create/delete recording for value-catalog HTTP fakes."""

    calls: list[str] = field(default_factory=list)
    rows: tuple[ValueT, ...] = ()
    last_create: ValueT | None = None
    last_delete: ValueT | None = None

    def record_list(self) -> tuple[ValueT, ...]:
        self.calls.append("list")
        return self.rows

    def record_create(self, value: ValueT) -> None:
        self.calls.append("create")
        self.last_create = value

    def record_delete(self, value: ValueT) -> None:
        self.calls.append("delete")
        self.last_delete = value


@dataclass
class FakeFormatCatalog(FakeValueCatalog[Format]):
    """Fake FormatCatalog for HTTP tests."""

    def formats(self) -> tuple[Format, ...]:
        return self.record_list()

    def create_format(self, format: Format) -> None:
        self.record_create(format)

    def delete_format(self, format: Format) -> None:
        self.record_delete(format)


@dataclass
class FakeEdgesCatalog(FakeValueCatalog[Edges]):
    """Fake EdgesCatalog for HTTP tests."""

    def edges_rows(self) -> tuple[Edges, ...]:
        return self.record_list()

    def create_edges(self, edges: Edges) -> None:
        self.record_create(edges)

    def delete_edges(self, edges: Edges) -> None:
        self.record_delete(edges)


@dataclass
class FakeChromaCatalog(FakeValueCatalog[Chroma]):
    """Fake ChromaCatalog for HTTP tests."""

    def chroma_rows(self) -> tuple[Chroma, ...]:
        return self.record_list()

    def create_chroma(self, chroma: Chroma) -> None:
        self.record_create(chroma)

    def delete_chroma(self, chroma: Chroma) -> None:
        self.record_delete(chroma)


@dataclass
class FakeCoatingCatalog(FakeValueCatalog[Coating]):
    """Fake CoatingCatalog for HTTP tests."""

    create_error: Exception | None = None
    delete_error: Exception | None = None

    def coatings(self) -> tuple[Coating, ...]:
        return self.record_list()

    def create_coating(self, coating: Coating) -> None:
        if self.create_error:
            raise self.create_error
        self.record_create(coating)

    def delete_coating(self, coating: Coating) -> None:
        if self.delete_error:
            raise self.delete_error
        self.record_delete(coating)


@dataclass
class FakeFilmCatalog:
    """Fake FilmCatalog for HTTP tests."""

    films_rows: tuple[Film, ...] = ()
    film_densities_rows: tuple[int, ...] = ()
    calls: list[str] = field(default_factory=list)
    missing_film_ids: set[int] = field(default_factory=set)
    created_film_id: int = 7
    last_create_film: (
        tuple[str, Money, FilmDensity, Coating, LaminateKind, Format | None] | None
    ) = None
    last_replace_film: (
        tuple[FilmID, str, Money, FilmDensity, Coating, LaminateKind, Format | None]
        | None
    ) = None

    def films(self) -> tuple[Film, ...]:
        self.calls.append("list_films")
        return self.films_rows

    def film(self, film_id: FilmID) -> Film:
        self.calls.append(f"get_film:{film_id.value}")
        if film_id.value in self.missing_film_ids:
            raise FilmNotFound("take", film_id)
        return self.films_rows[0]

    def create_film(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind=None,
        format=None,
    ) -> FilmID:
        self.calls.append("create_film")
        self.last_create_film = (name, price, density, coating, kind, format)
        return FilmID(self.created_film_id)

    def replace_film(
        self,
        film_id: FilmID,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind,
        format=None,
    ) -> None:
        self.calls.append(f"replace:{film_id.value}")
        self.last_replace_film = (
            film_id,
            name,
            price,
            density,
            coating,
            kind,
            format,
        )

    def delete_film(self, film_id: FilmID) -> None:
        if film_id.value in self.missing_film_ids:
            raise FilmNotFound("delete", film_id)
        self.calls.append(f"delete:{film_id.value}")

    def film_densities(self) -> tuple[int, ...]:
        self.calls.append("list_film_densities")
        return self.film_densities_rows


@dataclass
class FakeSheetCatalog:
    """Fake SheetCatalog for HTTP tests."""

    paper_types_rows: tuple[str, ...] = ()
    paper_densities_rows: tuple[int, ...] = ()
    calls: list[str] = field(default_factory=list)

    def sheets(self) -> tuple:
        return ()

    def sheet(self, sheet_id):
        raise SheetNotFound("take", sheet_id)

    def create_sheet(self, paper, sheet_format):
        return SheetID(1)

    def replace_sheet(self, sheet_id, paper, sheet_format) -> None:
        return None

    def delete_sheet(self, sheet_id) -> None:
        return None

    def paper_types(self) -> tuple[str, ...]:
        self.calls.append("list_paper_types")
        return self.paper_types_rows

    def paper_densities(self) -> tuple[int, ...]:
        self.calls.append("list_paper_densities")
        return self.paper_densities_rows


@dataclass
class FakeSpringCatalog:
    """Fake SpringCatalog for HTTP tests."""

    springs_rows: tuple[Spring, ...] = ()
    calls: list[str] = field(default_factory=list)
    missing_spring_ids: set[int] = field(default_factory=set)
    created_spring_id: int = 3
    last_create_spring: tuple[str, Money, SpringKind, int | None, int] | None = None
    last_replace_spring: (
        tuple[SpringID, str, Money, SpringKind, int | None, int] | None
    ) = None

    def springs(self) -> tuple[Spring, ...]:
        self.calls.append("list_springs")
        return self.springs_rows

    def spring(self, spring_id: SpringID) -> Spring:
        self.calls.append(f"get_spring:{spring_id.value}")
        if spring_id.value in self.missing_spring_ids:
            raise SpringNotFound("take", spring_id)
        return self.springs_rows[0]

    def create_spring(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> SpringID:
        self.calls.append("create_spring")
        self.last_create_spring = (name, price, kind, length, diameter)
        return SpringID(self.created_spring_id)

    def replace_spring(
        self,
        spring_id: SpringID,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> None:
        self.calls.append(f"replace:{spring_id.value}")
        self.last_replace_spring = (
            spring_id,
            name,
            price,
            kind,
            length,
            diameter,
        )

    def delete_spring(self, spring_id: SpringID) -> None:
        if spring_id.value in self.missing_spring_ids:
            raise SpringNotFound("delete", spring_id)
        self.calls.append(f"delete:{spring_id.value}")


@dataclass
class FakeStapleCatalog:
    """Fake staple catalog for HTTP tests."""

    created_id: int = 5
    calls: list[str] = field(default_factory=list)
    last_create: tuple[str, Money] | None = None

    def staples(self) -> tuple:
        return ()

    def create_staple(self, name: str, price: Money) -> StapleID:
        self.calls.append("create_staple")
        self.last_create = (name, price)
        return StapleID(self.created_id)


@dataclass
class FakePrinterCatalog:
    """Fake PrinterCatalog for HTTP tests."""

    printers_rows: tuple[Printer, ...] = ()
    missing_printer_ids: set[int] = field(default_factory=set)
    calls: list[str] = field(default_factory=list)
    last_replace_printer: tuple[PrinterID, str, PrinterPrices] | None = None

    def printers(self) -> tuple[Printer, ...]:
        self.calls.append("list")
        return self.printers_rows

    def printer(self, printer_id: PrinterID) -> Printer:
        self.calls.append(f"get:{printer_id.value}")
        return self.printers_rows[0]

    def create_printer(self, name: str, prices) -> PrinterID:
        self.calls.append("create_printer")
        return PrinterID(7)

    def replace_printer(
        self,
        printer_id: PrinterID,
        name: str,
        prices: PrinterPrices,
    ) -> None:
        if printer_id.value in self.missing_printer_ids:
            raise PrinterNotFound("replace", printer_id)
        self.calls.append(f"replace:{printer_id.value}")
        self.last_replace_printer = (printer_id, name, prices)

    def delete_printer(self, printer_id: PrinterID) -> None:
        self.calls.append(f"delete:{printer_id.value}")


@dataclass
class FakeLaminatorCatalog:
    """Fake laminator catalog for HTTP tests."""

    laminators_rows: tuple[Laminator, ...] = ()
    calls: list[str] = field(default_factory=list)
    created_laminator_id: int = 4
    last_create_laminator: tuple[str, Money, LaminateKind] | None = None
    last_replace_laminator: tuple[LaminatorID, str, Money, LaminateKind] | None = None

    def laminators(self) -> tuple[Laminator, ...]:
        self.calls.append("list_laminators")
        return self.laminators_rows

    def laminator(self, laminator_id: LaminatorID) -> Laminator:
        self.calls.append(f"get_laminator:{laminator_id.value}")
        return self.laminators_rows[0]

    def create_laminator(
        self,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> LaminatorID:
        self.calls.append("create_laminator")
        self.last_create_laminator = (name, startup, kind)
        return LaminatorID(self.created_laminator_id)

    def replace_laminator(
        self,
        laminator_id: LaminatorID,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> None:
        self.calls.append(f"replace:{laminator_id.value}")
        self.last_replace_laminator = (laminator_id, name, startup, kind)


@dataclass
class FakeStapleBinderCatalog:
    """Fake staple binder catalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)

    def staple_binders(self) -> tuple:
        return ()

    def create_staple_binder(self, name: str, startup: Money) -> StapleBinderID:
        self.calls.append("create_staple_binder")
        return StapleBinderID(8)


@dataclass
class FakePressOperatorCatalog:
    """Fake PressOperatorCatalog for HTTP tests."""

    missing_press_operator_ids: set[int] = field(default_factory=set)
    calls: list[str] = field(default_factory=list)
    last_replace_press_operator: tuple[PressOperatorID, str, Money] | None = None

    def press_operators(self) -> tuple:
        return ()

    def press_operator(self, operator_id: PressOperatorID) -> PressOperator:
        raise PressOperatorNotFound("take", operator_id)


    def create_press_operator(
        self,
        name: str,
        salary_by_operation: Money,
    ) -> PressOperatorID:
        self.calls.append("create_press_operator")
        return PressOperatorID(3)

    def replace_press_operator(
        self,
        operator_id: PressOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        if operator_id.value in self.missing_press_operator_ids:
            raise PressOperatorNotFound("replace", operator_id)
        self.calls.append(f"replace:{operator_id.value}")
        self.last_replace_press_operator = (
            operator_id,
            name,
            salary_by_operation,
        )

    def delete_press_operator(self, operator_id: PressOperatorID) -> None:
        return None


@dataclass
class FakeStapleOperatorCatalog:
    """Fake staple operator catalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)

    def staple_operators(self) -> tuple:
        return ()

    def create_staple_operator(self, name: str, salary_by_operation: Money) -> StapleOperatorID:
        self.calls.append("create_staple_operator")
        return StapleOperatorID(4)