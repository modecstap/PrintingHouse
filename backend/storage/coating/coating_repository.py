"""SQL implementation of ``CoatingRepository``."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.coating import (
    Coating,
    CoatingAlreadyExists,
    CoatingInUse,
    CoatingNotFound,
)
from backend.storage.coating.tables import CoatingRow


__all__ = ["SqlCoatingRepository"]


class SqlCoatingRepository:
    """Loads and stores coating rows in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def all(self) -> tuple[Coating, ...]:
        """Returns every stored coating row.

        :return: the tuple[Coating, ...] result.
        """
        stmt = select(CoatingRow).order_by(CoatingRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(Coating(name=row.name) for row in rows)

    def new(self, coating: Coating) -> None:
        """Inserts a new row or rejects a duplicate name.

        :param coating: the coating value.

        :raises CoatingAlreadyExists: if a matching row already exists.
        """
        if self._matching_row(coating) is not None:
            raise CoatingAlreadyExists(coating)
        row = CoatingRow(name=coating.name)
        self._session.add(row)
        self._session.flush()

    def delete(self, coating: Coating) -> None:
        """Removes the row whose name equals this value.

        :param coating:

        :raises CoatingNotFound: if there is no matching row.
        :raises CoatingInUse: if a film still references this coating.
        """
        row = self._matching_row(coating)
        if row is None:
            raise CoatingNotFound("delete", coating)
        self._session.delete(row)
        try:
            self._session.flush()
        except IntegrityError as exc:
            raise CoatingInUse(coating) from exc

    def coating_from_row_id(self, coating_id: int) -> Coating:
        """Loads a coating by catalog table id.

        :param coating_id: ``coatings.id``.

        :raises RuntimeError: if the row is missing (broken FK).

        :return: the Coating value.
        """
        row = self._session.get(CoatingRow, coating_id)
        if row is None:
            raise RuntimeError(f"coatings.id={coating_id} missing")
        return Coating(name=row.name)

    def _matching_row(self, coating: Coating) -> CoatingRow | None:
        """Returns the row matching this coating name, if any.

        :param coating: the coating value.

        :return: the CoatingRow or None.
        """
        stmt = (
            select(CoatingRow)
            .where(CoatingRow.name == coating.name)
            .limit(1)
        )
        return self._session.execute(stmt).scalars().first()