"""SQL implementation of ``ChromaRepository``."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.chroma import Chroma, ChromaAlreadyExists, ChromaNotFound, ChromaInUse
from backend.new_core.values import Percent
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.chroma.tables import ChromaRow


__all__ = ["SqlChromaRepository"]


class SqlChromaRepository:
    """Loads and stores chroma rows in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def all(self) -> tuple[Chroma, ...]:
        """Returns every stored chroma row.

        :return: the tuple[Chroma, ...] result.
        """
        stmt = select(ChromaRow).order_by(ChromaRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(self._chroma_from_row(row) for row in rows)

    def new(self, chroma: Chroma) -> None:
        """Inserts a new row or rejects a duplicate tuple.

        :param chroma: the chroma value.

        :raises ChromaAlreadyExists: if a matching row already exists.
        """
        if self._matching_row(chroma) is not None:
            raise ChromaAlreadyExists(chroma)
        row = ChromaRow(
            name=chroma.name,
            cyan=chroma.cyan.value,
            magenta=chroma.magenta.value,
            yellow=chroma.yellow.value,
            black=chroma.black.value,
        )
        self._session.add(row)
        self._session.flush()

    def delete(self, chroma: Chroma) -> None:
        """Removes the row matching this chroma value.

        :param chroma:

        :raises ChromaNotFound: if there is no matching row.
        """
        row = self._matching_row(chroma)
        if row is None:
            raise ChromaNotFound("delete", chroma)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, ChromaInUse(chroma))

    def find_or_add(self, chroma: Chroma) -> int:
        """Returns an existing row matching this value or inserts one.

        :param chroma: the chroma value.

        :return: the table primary key.
        """
        row = self._matching_row(chroma)
        if row is not None:
            return row.id
        row = ChromaRow(
            name=chroma.name,
            cyan=chroma.cyan.value,
            magenta=chroma.magenta.value,
            yellow=chroma.yellow.value,
            black=chroma.black.value,
        )
        self._session.add(row)
        self._session.flush()
        return row.id

    def id_of(self, chroma: Chroma) -> int:
        """Returns the catalog id for this chroma value.

        :param chroma: the chroma value.

        :raises ChromaNotFound: if there is no matching row.

        :return: the table primary key.
        """
        row = self._matching_row(chroma)
        if row is None:
            raise ChromaNotFound("take", chroma)
        return row.id

    def chroma_from_row_id(self, chroma_id: int) -> Chroma:
        """Loads chroma by catalog table id.

        :param chroma_id: ``chroma.id``.

        :raises RuntimeError: if the row is missing (broken FK).

        :return: the Chroma value.
        """
        row = self._session.get(ChromaRow, chroma_id)
        if row is None:
            raise RuntimeError(f"chroma.id={chroma_id} missing")
        return self._chroma_from_row(row)

    @staticmethod
    def _chroma_from_row(row: ChromaRow) -> Chroma:
        """Builds a domain chroma from a table row.

        :param row: the chroma row.

        :return: the Chroma value.
        """
        return Chroma(
            name=row.name,
            cyan=Percent(row.cyan),
            magenta=Percent(row.magenta),
            yellow=Percent(row.yellow),
            black=Percent(row.black),
        )

    def _matching_row(self, chroma: Chroma) -> ChromaRow | None:
        """Returns the row matching this chroma value, if any.

        :param chroma: the chroma value.

        :return: the ChromaRow or None.
        """
        stmt = (
            select(ChromaRow)
            .where(
                ChromaRow.name == chroma.name,
                ChromaRow.cyan == chroma.cyan.value,
                ChromaRow.magenta == chroma.magenta.value,
                ChromaRow.yellow == chroma.yellow.value,
                ChromaRow.black == chroma.black.value,
            )
            .limit(1)
        )
        return self._session.execute(stmt).scalars().first()