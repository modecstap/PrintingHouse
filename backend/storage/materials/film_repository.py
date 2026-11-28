"""SQL implementation of ``FilmRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.film_repository import FilmNotFound
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.values.money import Money
from backend.storage.materials.tables import FilmRow


__all__ = ["SqlFilmRepository"]

class SqlFilmRepository:
    """Loads and stores films in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, film_id: FilmID) -> Film:
        """Returns the film with this id.

        :param film_id: id of the film.

        :raises FilmNotFound: if there is no film.

        :return: the Film result.
        """
        row = self._session.get(FilmRow, film_id.value)
        if row is None:
            raise FilmNotFound("take", film_id)
        return self._film_from_row(film_id, row)

    def take_all(self) -> tuple[Film, ...]:
        """Returns every stored film.

        :return: the tuple[Film, ...] result.
        """
        stmt = select(FilmRow).order_by(FilmRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(self._film_from_row(FilmID(row.id), row) for row in rows)

    def add(self, name: str, price: Money, density: int) -> FilmID:
        """Inserts a new film; the database assigns the id.

        :param name: the name.
        :param price: the price.
        :param density: the density.

        :return: the FilmID result.
        """
        wrapped_density = FilmDensity(density)
        new_id = int(
            self._session.execute(
                text("SELECT nextval('film_id_seq')"),
            ).scalar_one(),
        )
        row = FilmRow(
            id=new_id,
            name=name,
            price=price.amount,
            density=wrapped_density.value,
        )
        self._session.add(row)
        self._session.flush()
        return FilmID(row.id)

    def replace(self, film: Film) -> None:
        """Overwrites non-id fields of an existing film.

        :param film:

        :raises FilmNotFound: if there is no film with this id.
        """
        row = self._session.get(FilmRow, film.id.value)
        if row is None:
            raise FilmNotFound("replace", film.id)
        row.name = film.name
        row.price = film.price.amount
        row.density = film.density.value
        self._session.flush()

    def delete(self, film_id: FilmID) -> None:
        """Removes the film with this id.

        :param film_id:

        :raises FilmNotFound: if there is no film.
        """
        row = self._session.get(FilmRow, film_id.value)
        if row is None:
            raise FilmNotFound("delete", film_id)
        self._session.delete(row)

    def distinct_film_densities(self) -> tuple[int, ...]:
        """Returns unique film densities across stored films.

        :return: the tuple[int, ...] result.
        """
        stmt = (
            select(FilmRow.density)
            .distinct()
            .order_by(FilmRow.density)
        )
        return tuple(self._session.execute(stmt).scalars().all())

    @staticmethod
    def _film_from_row(film_id: FilmID, row: FilmRow) -> Film:
        """Handles film from row.

        :param film_id: id of the film.
        :param row: the row.

        :return: the Film result.
        """
        return Film(
            id=film_id,
            name=row.name,
            price=Money(row.price),
            density=FilmDensity(row.density),
        )
