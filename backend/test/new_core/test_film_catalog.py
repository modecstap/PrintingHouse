"""FilmCatalog application service."""

from decimal import Decimal

import pytest

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.materials.film import FilmCatalog, FilmFactory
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

    film_id = catalog.create_film("gloss", price, 25, _DEFAULT_COATING)

    stored = catalog.film(film_id)
    assert stored.name == "gloss"
    assert stored.coating == _DEFAULT_COATING


def test_create_film_raises_when_coating_missing():
    catalog = _catalog(coatings=())
    price = Money(Decimal("1"))

    with pytest.raises(InvalidInput, match="покрытия нет"):
        catalog.create_film("x", price, 40, _DEFAULT_COATING)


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
    )
    film = catalog.film(film_id)
    catalog = FilmCatalog(
        films,
        FilmFactory(films),
        InMemoryCoatingRepository(()),
    )

    with pytest.raises(InvalidInput, match="покрытия нет"):
        catalog.replace_film(film)