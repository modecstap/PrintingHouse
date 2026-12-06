"""Materials catalog routes with fake film, sheet, and spring catalogs."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.materials.spring import SpringCatalog
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.coating import Coating
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    Film,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.staple import StapleID
from backend.new_core.materials.film import FilmNotFound
from backend.new_core.materials.sheet import SheetNotFound
from backend.new_core.materials.film import FilmDensity
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring import SpringNotFound
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase


__all__ = [
    "test_materials_films_require_token",
    "test_create_film_200_returns_assigned_id",
    "test_create_film_without_coating_422",
    "test_create_packet_film_200",
    "test_create_packet_film_without_format_422",
    "test_create_film_without_kind_422",
    "test_list_films_includes_kind",
    "test_replace_film_204",
    "test_get_film_404_when_service_raises_key_error",
    "test_delete_film_204",
    "test_paper_types_require_token",
    "test_paper_types_200_returns_list_from_service",
    "test_paper_types_empty_catalog_returns_empty_list",
    "test_paper_densities_require_token",
    "test_paper_densities_200_returns_list_from_service",
    "test_paper_densities_empty_catalog_returns_empty_list",
    "test_film_densities_require_token",
    "test_film_densities_200_returns_list_from_service",
    "test_film_densities_empty_catalog_returns_empty_list",
    "test_materials_springs_require_token",
    "test_create_bobbin_spring_200_returns_assigned_id",
    "test_create_strip_spring_200_returns_assigned_id",
    "test_replace_spring_204",
    "test_get_spring_404_when_missing",
    "test_delete_spring_204",
    "test_create_bobbin_with_length_422",
    "test_create_strip_without_length_422",
    "test_create_unknown_spring_kind_422",
    "test_create_spring_empty_name_422",
    "test_list_springs_includes_diameter",
    "test_get_spring_includes_diameter",
    "test_create_spring_without_diameter_422",
    "test_create_spring_non_positive_diameter_422",
]

@dataclass
class _FakeFilmCatalog:
    """Fake Film Catalog.
    """
    films_rows: tuple[Film, ...] = ()
    film_densities_rows: tuple[int, ...] = ()
    calls: list[str] = field(default_factory=list)
    missing_film_ids: set[int] = field(default_factory=set)
    created_film_id: int = 7
    last_create_film: (
        tuple[str, Money, int, Coating, LaminateKind, Format | None] | None
    ) = None
    last_replace_film: Film | None = None

    def films(self) -> tuple[Film, ...]:
        """Handles films.

        :return: the tuple[Film, ...] result.
        """
        self.calls.append("list_films")
        return self.films_rows

    def film(self, film_id: FilmID) -> Film:
        """Handles film.

        :param film_id: id of the film.

        :raises FilmNotFound: when the operation fails.

        :return: the Film result.
        """
        self.calls.append(f"get_film:{film_id.value}")
        if film_id.value in self.missing_film_ids:
            raise FilmNotFound("take", film_id)
        return self.films_rows[0]

    def create_film(
        self,
        name: str,
        price: Money,
        density: int,
        coating: Coating,
        kind=None,
        format=None,
    ) -> FilmID:
        """Creates a film.

        :param name: the name.
        :param price: the price.
        :param density: the density.
        :param coating: catalog coating from the request.

        :return: the FilmID result.
        """
        self.calls.append("create_film")
        self.last_create_film = (name, price, density, coating, kind, format)
        return FilmID(self.created_film_id)

    def replace_film(self, film: Film) -> None:
        """Replaces the film.

        :param film: the film.
        """
        self.calls.append(f"replace:{film.id.value}")
        self.last_replace_film = film

    def delete_film(self, film_id: FilmID) -> None:
        """Deletes the film.

        :param film_id: id of the film.

        :raises FilmNotFound: when the operation fails.
        """
        if film_id.value in self.missing_film_ids:
            raise FilmNotFound("delete", film_id)
        self.calls.append(f"delete:{film_id.value}")

    def film_densities(self) -> tuple[int, ...]:
        """Handles film densities.

        :return: the tuple[int, ...] result.
        """
        self.calls.append("list_film_densities")
        return self.film_densities_rows


@dataclass
class _FakeSheetCatalog:
    """Fake Sheet Catalog.
    """
    paper_types_rows: tuple[str, ...] = ()
    paper_densities_rows: tuple[int, ...] = ()
    calls: list[str] = field(default_factory=list)

    def sheets(self) -> tuple:
        """Handles sheets.

        :return: the tuple result.
        """
        return ()

    def sheet(self, sheet_id):
        """Handles sheet.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: when the operation fails.
        """
        raise SheetNotFound("take", sheet_id)

    def create_sheet(self, paper, sheet_format):
        """Creates a sheet.

        :param paper: the paper.
        :param sheet_format: the sheet format.

        :return: the computed value.
        """
        return SheetID(1)

    def replace_sheet(self, sheet) -> None:
        """Replaces the sheet.

        :param sheet: the sheet.
        """
        pass

    def delete_sheet(self, sheet_id) -> None:
        """Deletes the sheet.

        :param sheet_id: id of the sheet.
        """
        pass

    def paper_types(self) -> tuple[str, ...]:
        """Handles paper types.

        :return: the tuple[str, ...] result.
        """
        self.calls.append("list_paper_types")
        return self.paper_types_rows

    def paper_densities(self) -> tuple[int, ...]:
        """Handles paper densities.

        :return: the tuple[int, ...] result.
        """
        self.calls.append("list_paper_densities")
        return self.paper_densities_rows


@dataclass
class _FakeSpringCatalog:
    """Fake Spring Catalog."""

    springs_rows: tuple[Spring, ...] = ()
    calls: list[str] = field(default_factory=list)
    missing_spring_ids: set[int] = field(default_factory=set)
    created_spring_id: int = 3
    last_create_spring: tuple[str, Money, SpringKind, int | None, int] | None = None
    last_replace_spring: BobbinSpring | StripSpring | None = None

    def springs(self) -> tuple[Spring, ...]:
        """Returns stored springs."""
        self.calls.append("list_springs")
        return self.springs_rows

    def spring(self, spring_id: SpringID) -> Spring:
        """Returns one spring."""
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
        """Records create."""
        self.calls.append("create_spring")
        self.last_create_spring = (name, price, kind, length, diameter)
        return SpringID(self.created_spring_id)

    def replace_spring(self, spring: BobbinSpring | StripSpring) -> None:
        """Records replace."""
        self.calls.append(f"replace:{spring.id.value}")
        self.last_replace_spring = spring

    def delete_spring(self, spring_id: SpringID) -> None:
        """Records delete."""
        if spring_id.value in self.missing_spring_ids:
            raise SpringNotFound("delete", spring_id)
        self.calls.append(f"delete:{spring_id.value}")


_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


def _client_with_fakes(
    film_fake: _FakeFilmCatalog | None = None,
    sheet_fake: _FakeSheetCatalog | None = None,
    spring_fake: _FakeSpringCatalog | None = None,
    spring_catalog: SpringCatalog | None = None,
) -> tuple[TestClient, dict[str, str]]:
    """Handles client with fakes.

    :param film_fake: the film fake.
    :param sheet_fake: the sheet fake.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_film_catalog] = lambda: (
        film_fake if film_fake is not None else _FakeFilmCatalog()
    )
    app.dependency_overrides[dependencies.get_sheet_catalog] = lambda: (
        sheet_fake if sheet_fake is not None else _FakeSheetCatalog()
    )
    if spring_catalog is not None:
        app.dependency_overrides[dependencies.get_spring_catalog] = (
            lambda: spring_catalog
        )
    else:
        app.dependency_overrides[dependencies.get_spring_catalog] = lambda: (
            spring_fake if spring_fake is not None else _FakeSpringCatalog()
        )
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_materials_films_require_token():
    """Handles test materials films require token.
    """
    client, _ = _client_with_fakes()
    assert client.get("/api/materials/films").status_code == 401


def test_create_film_200_returns_assigned_id():
    """Handles test create film 200 returns assigned id.
    """
    fake = _FakeFilmCatalog(created_film_id=11)
    client, headers = _client_with_fakes(film_fake=fake)
    body = {
        "kind": "ROLL",
        "name": "matte",
        "price": "3.50",
        "density": 80,
        "coating": {"name": "Матовая"},
    }
    response = client.post("/api/materials/films", headers=headers, json=body)
    assert response.status_code == 200
    assert response.json() == {"id": 11}
    assert fake.calls == ["create_film"]
    assert fake.last_create_film == (
        "matte",
        Money(Decimal("3.50")),
        80,
        Coating("Матовая"),
        LaminateKind.ROLL,
        None,
    )
    assert "id" not in body


def test_create_film_without_coating_422():
    """POST without coating is rejected by the write DTO."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/films",
        headers=headers,
        json={"kind": "ROLL", "name": "matte", "price": "3.50", "density": 80},
    )
    assert response.status_code == 422


def test_create_film_without_kind_422():
    """Film write payload requires a discriminating kind."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/films",
        headers=headers,
        json={
            "name": "matte",
            "price": "3.50",
            "density": 80,
            "coating": {"name": "Матовая"},
        },
    )
    assert response.status_code == 422


def test_create_packet_film_200():
    """Creating packet film forwards kind and format to the catalog."""
    fake = _FakeFilmCatalog(created_film_id=15)
    client, headers = _client_with_fakes(film_fake=fake)
    body = {
        "kind": "PACKET",
        "name": "A4 pack",
        "price": "12",
        "density": 80,
        "coating": {"name": "Матовая"},
        "format": {"name": "A4", "width": 210, "height": 297},
    }
    response = client.post("/api/materials/films", headers=headers, json=body)
    assert response.status_code == 200
    assert response.json() == {"id": 15}
    assert fake.last_create_film == (
        "A4 pack",
        Money(Decimal("12")),
        80,
        Coating("Матовая"),
        LaminateKind.PACKET,
        Format(name="A4", width=210, height=297),
    )


def test_create_packet_film_without_format_422():
    """Packet film write DTO requires format."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/films",
        headers=headers,
        json={
            "kind": "PACKET",
            "name": "pack",
            "price": "1",
            "density": 80,
            "coating": {"name": "Матовая"},
        },
    )
    assert response.status_code == 422


def test_list_films_includes_kind():
    """List and get responses expose kind and optional packet format."""
    fake = _FakeFilmCatalog(
        films_rows=(
            RollFilm(
                id=FilmID(1),
                name="roll",
                price=Money(Decimal("3")),
                density=FilmDensity(80),
                coating=Coating("Матовая"),
            ),
            PacketFilm(
                id=FilmID(2),
                name="pack",
                price=Money(Decimal("10")),
                density=FilmDensity(90),
                coating=Coating("Матовая"),
                format=Format(name="A5", width=148, height=210),
            ),
        ),
    )
    client, headers = _client_with_fakes(film_fake=fake)
    list_response = client.get("/api/materials/films", headers=headers)
    assert list_response.status_code == 200
    assert list_response.json() == [
        {
            "id": 1,
            "name": "roll",
            "kind": "ROLL",
            "price": "3.00",
            "density": 80,
            "coating": {"name": "Матовая"},
            "format": None,
        },
        {
            "id": 2,
            "name": "pack",
            "kind": "PACKET",
            "price": "10.00",
            "density": 90,
            "coating": {"name": "Матовая"},
            "format": {"name": "A5", "width": 148, "height": 210},
        },
    ]
    get_response = client.get("/api/materials/films/1", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json()["kind"] == "ROLL"
    assert get_response.json()["format"] is None


def test_replace_film_204():
    """Handles test replace film 204.
    """
    fake = _FakeFilmCatalog()
    client, headers = _client_with_fakes(film_fake=fake)
    response = client.put(
        "/api/materials/films/5",
        headers=headers,
        json={
            "kind": "ROLL",
            "name": "gloss",
            "price": "1",
            "density": 90,
            "coating": {"name": "Матовая"},
        },
    )
    assert response.status_code == 204
    assert fake.calls == ["replace:5"]
    assert fake.last_replace_film == RollFilm(
        id=FilmID(5),
        name="gloss",
        price=Money(Decimal("1")),
        density=FilmDensity(90),
        coating=Coating("Матовая"),
    )


def test_get_film_404_when_service_raises_key_error():
    """Handles test get film 404 when service raises key error.
    """
    fake = _FakeFilmCatalog(
        films_rows=(
            RollFilm(
                id=FilmID(1),
                name="x",
                price=Money(Decimal("1")),
                density=FilmDensity(1),
                coating=Coating("Матовая"),
            ),
        ),
        missing_film_ids={9},
    )
    client, headers = _client_with_fakes(film_fake=fake)
    assert client.get(
        "/api/materials/films/9",
        headers=headers).status_code == 404


def test_delete_film_204():
    """Handles test delete film 204.
    """
    fake = _FakeFilmCatalog()
    client, headers = _client_with_fakes(film_fake=fake)
    response = client.delete("/api/materials/films/3", headers=headers)
    assert response.status_code == 204
    assert fake.calls == ["delete:3"]


def test_paper_types_require_token():
    """Handles test paper types require token.
    """
    client, _ = _client_with_fakes()
    assert client.get("/api/materials/paper-types").status_code == 401


def test_paper_types_200_returns_list_from_service():
    """Handles test paper types 200 returns list from service.
    """
    fake = _FakeSheetCatalog(paper_types_rows=("a", "b"))
    client, headers = _client_with_fakes(sheet_fake=fake)
    response = client.get("/api/materials/paper-types", headers=headers)
    assert response.status_code == 200
    assert response.json() == ["a", "b"]
    assert fake.calls == ["list_paper_types"]


def test_paper_types_empty_catalog_returns_empty_list():
    """Handles test paper types empty catalog returns empty list.
    """
    fake = _FakeSheetCatalog(paper_types_rows=())
    client, headers = _client_with_fakes(sheet_fake=fake)
    response = client.get("/api/materials/paper-types", headers=headers)
    assert response.status_code == 200
    assert response.json() == []
    assert fake.calls == ["list_paper_types"]


def test_paper_densities_require_token():
    """Handles test paper densities require token.
    """
    client, _ = _client_with_fakes()
    assert client.get("/api/materials/paper-densities").status_code == 401


def test_paper_densities_200_returns_list_from_service():
    """Handles test paper densities 200 returns list from service.
    """
    fake = _FakeSheetCatalog(paper_densities_rows=(80, 100))
    client, headers = _client_with_fakes(sheet_fake=fake)
    response = client.get("/api/materials/paper-densities", headers=headers)
    assert response.status_code == 200
    assert response.json() == [80, 100]
    assert fake.calls == ["list_paper_densities"]


def test_paper_densities_empty_catalog_returns_empty_list():
    """Handles test paper densities empty catalog returns empty list.
    """
    fake = _FakeSheetCatalog(paper_densities_rows=())
    client, headers = _client_with_fakes(sheet_fake=fake)
    response = client.get("/api/materials/paper-densities", headers=headers)
    assert response.status_code == 200
    assert response.json() == []
    assert fake.calls == ["list_paper_densities"]


def test_film_densities_require_token():
    """Handles test film densities require token.
    """
    client, _ = _client_with_fakes()
    assert client.get("/api/materials/film-densities").status_code == 401


def test_film_densities_200_returns_list_from_service():
    """Handles test film densities 200 returns list from service.
    """
    fake = _FakeFilmCatalog(film_densities_rows=(50, 120))
    client, headers = _client_with_fakes(film_fake=fake)
    response = client.get("/api/materials/film-densities", headers=headers)
    assert response.status_code == 200
    assert response.json() == [50, 120]
    assert fake.calls == ["list_film_densities"]


def test_film_densities_empty_catalog_returns_empty_list():
    """Handles test film densities empty catalog returns empty list.
    """
    fake = _FakeFilmCatalog(film_densities_rows=())
    client, headers = _client_with_fakes(film_fake=fake)
    response = client.get("/api/materials/film-densities", headers=headers)
    assert response.status_code == 200
    assert response.json() == []
    assert fake.calls == ["list_film_densities"]


def test_materials_springs_require_token():
    """Spring list requires authentication."""
    client, _ = _client_with_fakes()
    assert client.get("/api/materials/springs").status_code == 401


def test_create_bobbin_spring_200_returns_assigned_id():
    """Creating a bobbin returns the store-assigned id."""
    fake = _FakeSpringCatalog(created_spring_id=11)
    client, headers = _client_with_fakes(spring_fake=fake)
    body = {"kind": "BOBBIN", "name": "wire", "price": "100", "diameter": 9}
    response = client.post("/api/materials/springs", headers=headers, json=body)
    assert response.status_code == 200
    assert response.json() == {"id": 11}
    assert fake.calls == ["create_spring"]
    assert fake.last_create_spring == (
        "wire",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        None,
        9,
    )


def test_create_strip_spring_200_returns_assigned_id():
    """Creating a strip includes length in the service call."""
    fake = _FakeSpringCatalog(created_spring_id=12)
    client, headers = _client_with_fakes(spring_fake=fake)
    body = {
        "kind": "STRIP",
        "name": "cut",
        "price": "40",
        "length": 500,
        "diameter": 12,
    }
    response = client.post("/api/materials/springs", headers=headers, json=body)
    assert response.status_code == 200
    assert response.json() == {"id": 12}
    assert fake.last_create_spring == (
        "cut",
        Money(Decimal("40")),
        SpringKind.STRIP,
        500,
        12,
    )


def test_replace_spring_204():
    """Replace maps DTO to domain and returns 204."""
    fake = _FakeSpringCatalog()
    client, headers = _client_with_fakes(spring_fake=fake)
    response = client.put(
        "/api/materials/springs/5",
        headers=headers,
        json={
            "kind": "STRIP",
            "name": "s2",
            "price": "2",
            "length": 300,
            "diameter": 9,
        },
    )
    assert response.status_code == 204
    assert fake.calls == ["replace:5"]
    assert fake.last_replace_spring == StripSpring(
        SpringID(5),
        "s2",
        Money(Decimal("2")),
        length=300,
        diameter=9,
    )


def test_get_spring_404_when_missing():
    """Missing spring id maps to HTTP 404."""
    fake = _FakeSpringCatalog(
        springs_rows=(
            BobbinSpring(SpringID(1), "x", Money(Decimal("1")), diameter=9),
        ),
        missing_spring_ids={9},
    )
    client, headers = _client_with_fakes(spring_fake=fake)
    assert client.get(
        "/api/materials/springs/9",
        headers=headers,
    ).status_code == 404


def test_delete_spring_204():
    """Delete returns 204 when the row exists."""
    fake = _FakeSpringCatalog()
    client, headers = _client_with_fakes(spring_fake=fake)
    response = client.delete("/api/materials/springs/3", headers=headers)
    assert response.status_code == 204
    assert fake.calls == ["delete:3"]


def test_create_bobbin_with_length_422():
    """Bobbin payload must not include length."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "BOBBIN", "name": "b", "price": "1", "diameter": 9, "length": 100},
    )
    assert response.status_code == 422


def test_create_strip_without_length_422():
    """Strip payload must include length."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "STRIP", "name": "s", "price": "1", "diameter": 9},
    )
    assert response.status_code == 422


def test_create_unknown_spring_kind_422():
    """Unknown kind is rejected before the catalog runs."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "COIL", "name": "x", "price": "1"},
    )
    assert response.status_code == 422


def test_create_spring_empty_name_422():
    """Blank spring name is rejected and nothing is stored."""
    springs = InMemorySpringRepository()
    catalog = SpringCatalog(springs, SpringFactory(springs))
    client, headers = _client_with_fakes(spring_catalog=catalog)
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "BOBBIN", "name": "   ", "price": "1", "diameter": 9},
    )
    assert response.status_code == 422
    assert catalog.springs() == ()


def test_list_springs_includes_diameter():
    """List response includes diameter for bobbin and strip."""
    fake = _FakeSpringCatalog(
        springs_rows=(
            BobbinSpring(SpringID(1), "bob", Money(Decimal("10")), diameter=9),
            StripSpring(
                SpringID(2),
                "strip",
                Money(Decimal("20")),
                length=400,
                diameter=12,
            ),
        ),
    )
    client, headers = _client_with_fakes(spring_fake=fake)
    response = client.get("/api/materials/springs", headers=headers)
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "name": "bob",
            "kind": "BOBBIN",
            "price": "10.00",
            "diameter": 9,
            "length": None,
        },
        {
            "id": 2,
            "name": "strip",
            "kind": "STRIP",
            "price": "20.00",
            "diameter": 12,
            "length": 400,
        },
    ]
    assert fake.calls == ["list_springs"]


def test_get_spring_includes_diameter():
    """Get by id includes diameter."""
    fake = _FakeSpringCatalog(
        springs_rows=(
            StripSpring(
                SpringID(7),
                "s",
                Money(Decimal("3")),
                length=100,
                diameter=9,
            ),
        ),
    )
    client, headers = _client_with_fakes(spring_fake=fake)
    response = client.get("/api/materials/springs/7", headers=headers)
    assert response.status_code == 200
    assert response.json() == {
        "id": 7,
        "name": "s",
        "kind": "STRIP",
        "price": "3.00",
        "diameter": 9,
        "length": 100,
    }
    assert fake.calls == ["get_spring:7"]


def test_create_spring_without_diameter_422():
    """Create without diameter is rejected by Pydantic."""
    client, headers = _client_with_fakes()
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "BOBBIN", "name": "b", "price": "1"},
    )
    assert response.status_code == 422


def test_create_spring_non_positive_diameter_422():
    """Non-positive diameter is rejected and nothing is stored."""
    springs = InMemorySpringRepository()
    catalog = SpringCatalog(springs, SpringFactory(springs))
    client, headers = _client_with_fakes(spring_catalog=catalog)
    response = client.post(
        "/api/materials/springs",
        headers=headers,
        json={"kind": "BOBBIN", "name": "b", "price": "1", "diameter": 0},
    )
    assert response.status_code == 422
    assert catalog.springs() == ()


_BINDING_CATALOG_LIST_PATHS = (
    "/api/materials/staples",
    "/api/materials/glues",
    "/api/equipment/staple-binders",
    "/api/equipment/glue-binders",
    "/api/equipment/spiral-binders",
    "/api/staff/staple-operators",
    "/api/staff/glue-operators",
    "/api/staff/spiral-operators",
)


@pytest.mark.parametrize("path", _BINDING_CATALOG_LIST_PATHS)
def test_binding_catalog_list_requires_token(path: str) -> None:
    """Each new catalog list route returns 401 without a token."""
    client, _ = _client_with_fakes()
    assert client.get(path).status_code == 401


@dataclass
class _FakeStapleCatalog:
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


def test_create_staple_returns_id() -> None:
    """POST /api/materials/staples returns the assigned id."""
    fake = _FakeStapleCatalog(created_id=5)
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(AuthConfig("unit-test-secret", "HS256", 60), _DummyDatabase())
    app.dependency_overrides[dependencies.get_staple_catalog] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: AuthConfig(
        "unit-test-secret",
        "HS256",
        60,
    )
    token = create_access_token("tester", AuthConfig("unit-test-secret", "HS256", 60))
    client = TestClient(app)
    response = client.post(
        "/api/materials/staples",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "стандарт", "price": "1.50"},
    )
    assert response.status_code == 200
    assert response.json() == {"id": 5}
    assert fake.calls == ["create_staple"]
    assert fake.last_create == ("стандарт", Money(Decimal("1.50")))
