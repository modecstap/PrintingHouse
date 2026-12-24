"""SQL implementation of ``FormatRepository``."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.format import Format, FormatNotFound, FormatTripleExists, FormatInUse
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.format.tables import FormatRow


__all__ = ["SqlFormatRepository"]


class SqlFormatRepository:
    """Loads and stores format rows in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def all(self) -> tuple[Format, ...]:
        """Returns every stored format row.

        :return: the tuple[Format, ...] result.
        """
        stmt = select(FormatRow).order_by(FormatRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            Format(name=row.name, height=row.height, width=row.width)
            for row in rows
        )

    def new(self, format: Format) -> None:
        """Inserts a new row or rejects a duplicate triple.

        :param format: the format value.

        :raises FormatTripleExists: if a matching row already exists.
        """
        if self._matching_row(format) is not None:
            raise FormatTripleExists(format)
        row = FormatRow(
            name=format.name,
            height=format.height,
            width=format.width,
        )
        self._session.add(row)
        self._session.flush()

    def delete(self, format: Format) -> None:
        """Removes the row whose name, height, and width equal this value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        """
        row = self._matching_row(format)
        if row is None:
            raise FormatNotFound("delete", format)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, FormatInUse(format))

    def find_or_add(self, format: Format) -> int:
        """Returns an existing row matching the format or inserts one.

        :param format: the format value.

        :return: the table primary key.
        """
        row = self._matching_row(format)
        if row is not None:
            return row.id
        row = FormatRow(
            name=format.name,
            height=format.height,
            width=format.width,
        )
        self._session.add(row)
        self._session.flush()
        return row.id

    def id_of(self, format: Format) -> int:
        """Returns the catalog id for this format value.

        :param format: the format value.

        :raises FormatNotFound: if there is no matching row.

        :return: the table primary key.
        """
        row = self._matching_row(format)
        if row is None:
            raise FormatNotFound("take", format)
        return row.id

    def format_from_row_id(self, format_id: int) -> Format:
        """Loads a format by catalog table id.

        :param format_id: ``formats.id``.

        :raises RuntimeError: if the row is missing (broken FK).

        :return: the Format value.
        """
        row = self._session.get(FormatRow, format_id)
        if row is None:
            raise RuntimeError(f"formats.id={format_id} missing")
        return Format(name=row.name, height=row.height, width=row.width)

    def _matching_row(self, format: Format) -> FormatRow | None:
        """Handles matching row.

        :param format: the format.

        :return: the FormatRow result or None.
        """
        stmt = (
            select(FormatRow)
            .where(
                FormatRow.name == format.name,
                FormatRow.height == format.height,
                FormatRow.width == format.width,
            )
            .limit(1)
        )
        return self._session.execute(stmt).scalars().first()