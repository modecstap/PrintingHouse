"""SQL implementation of ``FilmRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.coating import CoatingNotFound
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import Film, FilmID, PacketFilm, RollFilm
from backend.new_core.materials.film import FilmIdOccupied, FilmInUse, FilmNotFound
from backend.new_core.materials.film import FilmDensity, LaminateKind
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.coating import SqlCoatingRepository
from backend.storage.materials.film.tables import FilmRow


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
        return self._film_from_row(row, film_id)

    def take_all(self) -> tuple[Film, ...]:
        """Returns every stored film.

        :return: the tuple[Film, ...] result.
        """
        stmt = select(FilmRow).order_by(FilmRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._film_from_row(row, FilmID(row.id)) for row in rows
        )

    def next_id(self) -> FilmID:
        """Returns the next film id from the store sequence.

        :return: the FilmID result.
        """
        value = self._session.execute(
            text("SELECT nextval('film_id_seq')"),
        ).scalar_one()
        return FilmID(int(value))

    def save(self, film: Film) -> None:
        """Stores the film under its id.

        :param film:

        :raises FilmIdOccupied: if that id is already stored.
        """
        try:
            kind_fields = _film_kind_fields(film)
            row = FilmRow(
                id=film.id.value,
                name=film.name,
                price=film.price.amount,
                density=film.density.value,
                coating_id=self._coating_row_id(film),
                **kind_fields,
            )
            self._session.add(row)
            self._session.flush()
        except IntegrityError as exc:
            raise FilmIdOccupied("save", film.id) from exc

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
        row.coating_id = self._coating_row_id(film)
        kind_fields = _film_kind_fields(film)
        row.kind = kind_fields["kind"]
        row.format_name = kind_fields["format_name"]
        row.format_width = kind_fields["format_width"]
        row.format_height = kind_fields["format_height"]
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
        flush_or_raise_in_use(self._session, FilmInUse(film_id))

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

    def _coating_row_id(self, film: Film) -> int:
        """Resolves ``coatings.id`` for this film's coating name.

        :param film: the film.

        :raises CoatingNotFound: if the coating name is not stored.
        """
        coatings = SqlCoatingRepository(self._session)
        row = coatings._matching_row(film.coating)  # pylint: disable=protected-access
        if row is None:
            raise CoatingNotFound("take", film.coating)
        return row.id

    def _film_from_row(self, row: FilmRow, film_id: FilmID) -> Film:
        """Maps a storage row to a domain film.

        :param row: the row.
        :param film_id: id of the film.

        :return: ``RollFilm`` or ``PacketFilm``.
        """
        coating = SqlCoatingRepository(self._session).coating_from_row_id(
            row.coating_id,
        )
        price = Money(row.price)
        density = FilmDensity(row.density)
        if row.kind == LaminateKind.ROLL.value:
            return RollFilm(
                id=film_id,
                name=row.name,
                price=price,
                density=density,
                coating=coating,
            )
        if row.format_name is None or row.format_width is None or row.format_height is None:
            raise InvalidInput(
                subject="PacketFilm",
                reason="у пакетной плёнки должен быть формат",
            )
        packet_format = Format(
            row.format_name,
            row.format_height,
            row.format_width,
        )
        return PacketFilm(
            id=film_id,
            name=row.name,
            price=price,
            density=density,
            coating=coating,
            format=packet_format,
        )


def _film_kind_fields(film: Film) -> dict[str, str | int | None]:
    """Maps domain film kind and optional packet format to column values."""
    if isinstance(film, PacketFilm):
        return {
            "kind": LaminateKind.PACKET.value,
            "format_name": film.format.name,
            "format_width": film.format.width,
            "format_height": film.format.height,
        }
    if isinstance(film, RollFilm):
        return {
            "kind": LaminateKind.ROLL.value,
            "format_name": None,
            "format_width": None,
            "format_height": None,
        }
    raise InvalidInput("Film", f"неизвестный тип плёнки, id={film.id.value}")