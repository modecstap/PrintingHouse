"""Film catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import CatalogNotFound, CatalogStoreOperation

from backend.new_core.catalog.store import EntityRepository
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.values.money import Money


__all__ = ["FilmNotFound", "FilmRepository"]



class FilmNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        film_id: FilmID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param film_id: id of the row.
        """
        super().__init__(f"{operation}: плёнки нет, id={film_id.value}")

class FilmRepository(EntityRepository[Film, FilmID], Protocol):
    """Entity repository. Loads films by identity. The store assigns that id on add."""

    def take(self, film_id: FilmID) -> Film:
        """Returns the film with this id.

        :param film_id: id of the film.

        :raises FilmNotFound: if there is no film.
"""
        ...

    def take_all(self) -> tuple[Film, ...]:
        """Returns every stored film.
"""
        ...

    def add(self, name: str, price: Money, density: int) -> FilmID:
        """Inserts this film; the store assigns the id.

        :param name: the name.
        :param price: the price.
        :param density: the density.
"""
        ...

    def replace(self, film: Film) -> None:
        """Overwrites non-id fields of an existing film.

        :param film:

        :raises FilmNotFound: if there is no film with this id.
        """
        ...

    def delete(self, film_id: FilmID) -> None:
        """Removes the film with this id.

        :param film_id:

        :raises FilmNotFound: if there is no film.
        """
        ...

    def distinct_film_densities(self) -> tuple[int, ...]:
        """Returns unique film densities across stored films.
"""
        ...
