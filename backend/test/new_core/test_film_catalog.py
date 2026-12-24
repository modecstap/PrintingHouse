"""FilmCatalog application service."""

from decimal import Decimal

import pytest

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    FilmCatalog,
    FilmDensity,
    FilmFactory,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import (
    InMemoryCoatingRepository,
    InMemoryFilmRepository,
)

_DEFAULT_COATING = Coating("Матовая")


def _catalog(
    coatings: tuple[Coating, ...] = (_DEFAULT_COATING,),
) -> FilmCatalog:
    films = InMemoryFilmRepository()
    return FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository(coatings),
    )


def test_create_film_stores_row_when_coating_exists():
    catalog = _catalog()
    price = Money(Decimal("2.50"))

    film_id = catalog.create_film(
        "gloss",
        price,
        FilmDensity(25),
        _DEFAULT_COATING,
        LaminateKind.ROLL,
    )

    stored = catalog.film(film_id)
    assert stored.name == "gloss"
    assert stored.coating == _DEFAULT_COATING


def test_create_film_raises_when_coating_missing():
    catalog = _catalog(coatings=())
    price = Money(Decimal("1"))

    with pytest.raises(InvalidInput, match="покрытия нет"):
        catalog.create_film("x", price, FilmDensity(40), _DEFAULT_COATING, LaminateKind.ROLL)


def test_replace_film_raises_when_coating_missing():
    films = InMemoryFilmRepository()
    catalog = FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository((_DEFAULT_COATING,)),
    )
    film_id = catalog.create_film(
        "a",
        Money(Decimal("1")),
        FilmDensity(50),
        _DEFAULT_COATING,
        LaminateKind.ROLL,
    )
    catalog = FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository(()),
    )

    with pytest.raises(InvalidInput, match="покрытия нет"):
        catalog.replace_film(
            film_id,
            "a",
            Money(Decimal("1")),
            FilmDensity(50),
            _DEFAULT_COATING,
            LaminateKind.ROLL,
        )


def test_replace_roll_film_rejects_kind_change():
    catalog = _catalog()
    film_id = catalog.create_film(
        "roll",
        Money(Decimal("1")),
        FilmDensity(50),
        _DEFAULT_COATING,
        LaminateKind.ROLL,
    )

    with pytest.raises(InvalidInput, match="нельзя сменить тип"):
        catalog.replace_film(
            film_id,
            "roll",
            Money(Decimal("1")),
            FilmDensity(50),
            _DEFAULT_COATING,
            LaminateKind.PACKET,
            Format("A4", 297, 210),
        )

    assert isinstance(catalog.film(film_id), RollFilm)


def test_create_packet_film_stores_format():
    catalog = _catalog()
    packet_format = Format("A4", 297, 210)
    price = Money(Decimal("8"))

    film_id = catalog.create_film(
        "packet",
        price,
        FilmDensity(35),
        _DEFAULT_COATING,
        LaminateKind.PACKET,
        packet_format,
    )

    stored = catalog.film(film_id)
    assert isinstance(stored, PacketFilm)
    assert stored.format == packet_format