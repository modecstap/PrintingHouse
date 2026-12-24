"""Materials catalog routes with fake film, sheet, and spring catalogs."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.new_core.materials.spring import SpringCatalog
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.coating import Coating
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    FilmCatalog,
    FilmFactory,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.film import FilmDensity
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import (
    InMemoryCoatingRepository,
    InMemoryFilmRepository,
    InMemorySpringRepository,
)
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeFilmCatalog,
    FakeSheetCatalog,
    FakeSpringCatalog,
    FakeStapleCatalog,
    catalog_http_client,
)


__all__ = [
    "test_materials_films_require_token",
    "test_create_film_200_returns_assigned_id",
    "test_create_film_without_coating_422",
    "test_create_packet_film_200",
    "test_create_packet_film_without_format_422",
    "test_create_film_without_kind_422",
    "test_list_films_includes_kind",
    "test_replace_film_204",
    "test_replace_roll_film_rejects_kind_change",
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
    "test_replace_bobbin_spring_rejects_kind_change",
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

_DEFAULT_COATING = Coating("Матовая")


def _film_catalog() -> FilmCatalog:
    films = InMemoryFilmRepository()
    return FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository((_DEFAULT_COATING,)),
    )


def _spring_catalog() -> SpringCatalog:
    springs = InMemorySpringRepository()
    return SpringCatalog(springs, SpringFactory(springs))


def _client_with_fakes(
    film_fake: FakeFilmCatalog | None = None,
    sheet_fake: FakeSheetCatalog | None = None,
    spring_fake: FakeSpringCatalog | None = None,
    spring_catalog: SpringCatalog | None = None,
    film_catalog: FilmCatalog | None = None,
):
    if film_catalog is not None:
        film_dep: FilmCatalog | FakeFilmCatalog = film_catalog
    elif film_fake is not None:
        film_dep = film_fake
    else:
        film_dep = FakeFilmCatalog()
    overrides = {
        dependencies.get_film_catalog: lambda: film_dep,
        dependencies.get_sheet_catalog: lambda: (
            sheet_fake if sheet_fake is not None else FakeSheetCatalog()
        ),
    }
    if spring_catalog is not None:
        overrides[dependencies.get_spring_catalog] = lambda: spring_catalog
    else:
        overrides[dependencies.get_spring_catalog] = lambda: (
            spring_fake if spring_fake is not None else FakeSpringCatalog()
        )
    return catalog_http_client(overrides)


def test_materials_films_require_token():
    """Handles test materials films require token.
    """
    with _client_with_fakes() as (client, _):
        assert client.get("/api/materials/films").status_code == 401


def test_create_film_200_returns_assigned_id():
    """Handles test create film 200 returns assigned id.
    """
    fake = FakeFilmCatalog(created_film_id=11)
    with _client_with_fakes(film_fake=fake) as (client, headers):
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
            FilmDensity(80),
            Coating("Матовая"),
            LaminateKind.ROLL,
            None,
        )
        assert "id" not in body


def test_create_film_without_coating_422():
    """POST without coating is rejected by the write DTO."""
    with _client_with_fakes() as (client, headers):
        response = client.post(
            "/api/materials/films",
            headers=headers,
            json={"kind": "ROLL", "name": "matte", "price": "3.50", "density": 80},
        )
        assert response.status_code == 422


def test_create_film_without_kind_422():
    """Film write payload requires a discriminating kind."""
    with _client_with_fakes() as (client, headers):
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
    fake = FakeFilmCatalog(created_film_id=15)
    with _client_with_fakes(film_fake=fake) as (client, headers):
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
            FilmDensity(80),
            Coating("Матовая"),
            LaminateKind.PACKET,
            Format(name="A4", width=210, height=297),
        )


def test_create_packet_film_without_format_422():
    """Packet film write DTO requires format."""
    with _client_with_fakes() as (client, headers):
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
    fake = FakeFilmCatalog(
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
    with _client_with_fakes(film_fake=fake) as (client, headers):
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
    fake = FakeFilmCatalog()
    with _client_with_fakes(film_fake=fake) as (client, headers):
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
        assert fake.last_replace_film == (
            FilmID(5),
            "gloss",
            Money(Decimal("1")),
            FilmDensity(90),
            Coating("Матовая"),
            LaminateKind.ROLL,
            None,
        )


def test_replace_roll_film_rejects_kind_change():
    """PUT cannot change roll film to packet; stored row stays roll."""
    catalog = _film_catalog()
    with _client_with_fakes(film_catalog=catalog) as (client, headers):
        create = client.post(
            "/api/materials/films",
            headers=headers,
            json={
                "kind": "ROLL",
                "name": "roll",
                "price": "1",
                "density": 50,
                "coating": {"name": "Матовая"},
            },
        )
        assert create.status_code == 200
        film_id = create.json()["id"]

        response = client.put(
            f"/api/materials/films/{film_id}",
            headers=headers,
            json={
                "kind": "PACKET",
                "name": "roll",
                "price": "1",
                "density": 50,
                "coating": {"name": "Матовая"},
                "format": {"name": "A4", "width": 210, "height": 297},
            },
        )
        assert response.status_code == 422
        assert "нельзя сменить тип" in response.json()["detail"]
        assert isinstance(catalog.film(FilmID(film_id)), RollFilm)


def test_get_film_404_when_service_raises_key_error():
    """Handles test get film 404 when service raises key error.
    """
    fake = FakeFilmCatalog(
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
    with _client_with_fakes(film_fake=fake) as (client, headers):
        assert client.get(
            "/api/materials/films/9",
            headers=headers).status_code == 404


def test_delete_film_204():
    """Handles test delete film 204.
    """
    fake = FakeFilmCatalog()
    with _client_with_fakes(film_fake=fake) as (client, headers):
        response = client.delete("/api/materials/films/3", headers=headers)
        assert response.status_code == 204
        assert fake.calls == ["delete:3"]


def test_paper_types_require_token():
    """Handles test paper types require token.
    """
    with _client_with_fakes() as (client, _):
        assert client.get("/api/materials/paper-types").status_code == 401


def test_paper_types_200_returns_list_from_service():
    """Handles test paper types 200 returns list from service.
    """
    fake = FakeSheetCatalog(paper_types_rows=("a", "b"))
    with _client_with_fakes(sheet_fake=fake) as (client, headers):
        response = client.get("/api/materials/paper-types", headers=headers)
        assert response.status_code == 200
        assert response.json() == ["a", "b"]
        assert fake.calls == ["list_paper_types"]


def test_paper_types_empty_catalog_returns_empty_list():
    """Handles test paper types empty catalog returns empty list.
    """
    fake = FakeSheetCatalog(paper_types_rows=())
    with _client_with_fakes(sheet_fake=fake) as (client, headers):
        response = client.get("/api/materials/paper-types", headers=headers)
        assert response.status_code == 200
        assert response.json() == []
        assert fake.calls == ["list_paper_types"]


def test_paper_densities_require_token():
    """Handles test paper densities require token.
    """
    with _client_with_fakes() as (client, _):
        assert client.get("/api/materials/paper-densities").status_code == 401


def test_paper_densities_200_returns_list_from_service():
    """Handles test paper densities 200 returns list from service.
    """
    fake = FakeSheetCatalog(paper_densities_rows=(80, 100))
    with _client_with_fakes(sheet_fake=fake) as (client, headers):
        response = client.get("/api/materials/paper-densities", headers=headers)
        assert response.status_code == 200
        assert response.json() == [80, 100]
        assert fake.calls == ["list_paper_densities"]


def test_paper_densities_empty_catalog_returns_empty_list():
    """Handles test paper densities empty catalog returns empty list.
    """
    fake = FakeSheetCatalog(paper_densities_rows=())
    with _client_with_fakes(sheet_fake=fake) as (client, headers):
        response = client.get("/api/materials/paper-densities", headers=headers)
        assert response.status_code == 200
        assert response.json() == []
        assert fake.calls == ["list_paper_densities"]


def test_film_densities_require_token():
    """Handles test film densities require token.
    """
    with _client_with_fakes() as (client, _):
        assert client.get("/api/materials/film-densities").status_code == 401


def test_film_densities_200_returns_list_from_service():
    """Handles test film densities 200 returns list from service.
    """
    fake = FakeFilmCatalog(film_densities_rows=(50, 120))
    with _client_with_fakes(film_fake=fake) as (client, headers):
        response = client.get("/api/materials/film-densities", headers=headers)
        assert response.status_code == 200
        assert response.json() == [50, 120]
        assert fake.calls == ["list_film_densities"]


def test_film_densities_empty_catalog_returns_empty_list():
    """Handles test film densities empty catalog returns empty list.
    """
    fake = FakeFilmCatalog(film_densities_rows=())
    with _client_with_fakes(film_fake=fake) as (client, headers):
        response = client.get("/api/materials/film-densities", headers=headers)
        assert response.status_code == 200
        assert response.json() == []
        assert fake.calls == ["list_film_densities"]


def test_materials_springs_require_token():
    """Spring list requires authentication."""
    with _client_with_fakes() as (client, _):
        assert client.get("/api/materials/springs").status_code == 401


def test_create_bobbin_spring_200_returns_assigned_id():
    """Creating a bobbin returns the store-assigned id."""
    fake = FakeSpringCatalog(created_spring_id=11)
    with _client_with_fakes(spring_fake=fake) as (client, headers):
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
    fake = FakeSpringCatalog(created_spring_id=12)
    with _client_with_fakes(spring_fake=fake) as (client, headers):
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
    fake = FakeSpringCatalog()
    with _client_with_fakes(spring_fake=fake) as (client, headers):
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
        assert fake.last_replace_spring == (
            SpringID(5),
            "s2",
            Money(Decimal("2")),
            SpringKind.STRIP,
            300,
            9,
        )


def test_replace_bobbin_spring_rejects_kind_change():
    """PUT cannot change bobbin spring to strip; stored row stays bobbin."""
    catalog = _spring_catalog()
    with _client_with_fakes(spring_catalog=catalog) as (client, headers):
        create = client.post(
            "/api/materials/springs",
            headers=headers,
            json={
                "kind": "BOBBIN",
                "name": "bob",
                "price": "1",
                "diameter": 9,
            },
        )
        assert create.status_code == 200
        spring_id = create.json()["id"]

        response = client.put(
            f"/api/materials/springs/{spring_id}",
            headers=headers,
            json={
                "kind": "STRIP",
                "name": "bob",
                "price": "1",
                "length": 500,
                "diameter": 9,
            },
        )
        assert response.status_code == 422
        assert "нельзя сменить тип" in response.json()["detail"]
        assert isinstance(catalog.spring(SpringID(spring_id)), BobbinSpring)


def test_get_spring_404_when_missing():
    """Missing spring id maps to HTTP 404."""
    fake = FakeSpringCatalog(
        springs_rows=(
            BobbinSpring(SpringID(1), "x", Money(Decimal("1")), diameter=9),
        ),
        missing_spring_ids={9},
    )
    with _client_with_fakes(spring_fake=fake) as (client, headers):
        assert client.get(
            "/api/materials/springs/9",
            headers=headers,
        ).status_code == 404


def test_delete_spring_204():
    """Delete returns 204 when the row exists."""
    fake = FakeSpringCatalog()
    with _client_with_fakes(spring_fake=fake) as (client, headers):
        response = client.delete("/api/materials/springs/3", headers=headers)
        assert response.status_code == 204
        assert fake.calls == ["delete:3"]


def test_create_bobbin_with_length_422():
    """Bobbin payload must not include length."""
    with _client_with_fakes() as (client, headers):
        response = client.post(
            "/api/materials/springs",
            headers=headers,
            json={"kind": "BOBBIN", "name": "b", "price": "1", "diameter": 9, "length": 100},
        )
        assert response.status_code == 422


def test_create_strip_without_length_422():
    """Strip payload must include length."""
    with _client_with_fakes() as (client, headers):
        response = client.post(
            "/api/materials/springs",
            headers=headers,
            json={"kind": "STRIP", "name": "s", "price": "1", "diameter": 9},
        )
        assert response.status_code == 422


def test_create_unknown_spring_kind_422():
    """Unknown kind is rejected before the catalog runs."""
    with _client_with_fakes() as (client, headers):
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
    with _client_with_fakes(spring_catalog=catalog) as (client, headers):
        response = client.post(
            "/api/materials/springs",
            headers=headers,
            json={"kind": "BOBBIN", "name": "   ", "price": "1", "diameter": 9},
        )
        assert response.status_code == 422
        assert catalog.springs() == ()


def test_list_springs_includes_diameter():
    """List response includes diameter for bobbin and strip."""
    fake = FakeSpringCatalog(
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
    with _client_with_fakes(spring_fake=fake) as (client, headers):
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
    fake = FakeSpringCatalog(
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
    with _client_with_fakes(spring_fake=fake) as (client, headers):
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
    with _client_with_fakes() as (client, headers):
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
    with _client_with_fakes(spring_catalog=catalog) as (client, headers):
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
    with _client_with_fakes() as (client, _):
        assert client.get(path).status_code == 401


def test_create_staple_returns_id() -> None:
    """POST /api/materials/staples returns the assigned id."""
    fake = FakeStapleCatalog(created_id=5)
    with catalog_http_client(
        {dependencies.get_staple_catalog: lambda: fake},
    ) as (client, headers):
        response = client.post(
            "/api/materials/staples",
            headers=headers,
            json={"name": "стандарт", "price": "1.50"},
        )
        assert response.status_code == 200
        assert response.json() == {"id": 5}
        assert fake.calls == ["create_staple"]
        assert fake.last_create == ("стандарт", Money(Decimal("1.50")))
