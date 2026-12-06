"""FilmCatalog application service."""

from decimal import Decimal

import pytest

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    FilmCatalog,
    FilmFactory,
    LaminateKind,
    PacketFilm,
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
        25,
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
        catalog.create_film("x", price, 40, _DEFAULT_COATING, LaminateKind.ROLL)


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
        50,
        _DEFAULT_COATING,
        LaminateKind.ROLL,
    )
    film = catalog.film(film_id)
    catalog = FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository(()),
    )

    with pytest.raises(InvalidInput, match="покрытия нет"):
        catalog.replace_film(film)


def test_create_packet_film_stores_format():
    catalog = _catalog()
    packet_format = Format("A4", 297, 210)
    price = Money(Decimal("8"))

    film_id = catalog.create_film(
        "packet",
        price,
        35,
        _DEFAULT_COATING,
        LaminateKind.PACKET,
        packet_format,
    )

    stored = catalog.film(film_id)
    assert isinstance(stored, PacketFilm)
    assert stored.format == packet_format