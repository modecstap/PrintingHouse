"""Film catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)

from backend.new_core.store import EntityRepository
from backend.new_core.materials.film.film import Film, FilmID


__all__ = [
    "FilmIdOccupied",
    "FilmNotFound",
    "FilmInUse",
    "FilmRepository",
]

FilmStoreOperation = Literal["save"]


class FilmIdOccupied(CatalogIdOccupied):
    """Reports that a film id is already stored."""

    def __init__(
        self,
        operation: FilmStoreOperation,
        film_id: FilmID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param film_id: id of the film.
        """
        super().__init__(
            f"{operation}: плёнка уже есть, id={film_id.value}",
        )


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



class FilmInUse(StillReferenced):
    """Reports that another row still references this film."""

    def __init__(self, film_id: FilmID) -> None:
        """Builds the repository error text.

        :param film_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: плёнка используется, id={film_id.value}")


class FilmRepository(EntityRepository[Film, FilmID], Protocol):
    """Entity repository. Loads films by identity."""

    def take(self, film_id: FilmID) -> Film:
        """Returns the film with this id.

        :param film_id: id of the film.

        :raises FilmNotFound: if there is no film.
        :raises FilmInUse: if another row still references this film.
"""
        ...

    def take_all(self) -> tuple[Film, ...]:
        """Returns every stored film.
"""
        ...

    def next_id(self) -> FilmID:
        """Returns the next film id from the store sequence.
"""
        ...

    def save(self, film: Film) -> None:
        """Stores the film under its id.

        :param film:

        :raises FilmIdOccupied: if that id is already stored.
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
        :raises FilmInUse: if another row still references this catalog row.
        """
        ...

    def distinct_film_densities(self) -> tuple[int, ...]:
        """Returns unique film densities across stored films.
"""
        ...