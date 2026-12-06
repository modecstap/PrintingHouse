"""Builds film catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.coating.coating import Coating
from backend.new_core.materials.film.film import Film, RollFilm
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.values.money import Money


__all__ = ["FilmFactory"]


class FilmFactory:
    """Allocates film ids and builds films."""

    def __init__(self, films: FilmRepository) -> None:
        """Initializes this instance.

        :param films: the films.
        """
        self._films = films

    def create(
        self,
        name: str,
        price: Money,
        density: int,
        coating: Coating,
    ) -> Film:
        """Builds a film with a generated id.

        :param name: the name.
        :param price: the price.
        :param density: the density.
        :param coating: catalog coating for this film.

        :return: the Film result.
        """
        return RollFilm(
            id=self._films.next_id(),
            name=name,
            price=price,
            density=FilmDensity(density),
            coating=coating,
        )