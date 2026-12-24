"""SQL implementation of ``LaminatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.equipment.laminator import Laminator, LaminatorFactory, LaminatorID
from backend.new_core.equipment.laminator import (
    LaminatorIdOccupied,
    LaminatorNotFound, LaminatorInUse
)
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.equipment.laminator.tables import LaminatorRow


__all__ = ["SqlLaminatorRepository"]


class SqlLaminatorRepository:
    """Loads and stores laminators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, laminator_id: LaminatorID) -> Laminator:
        """Returns the laminator with this id.

        :param laminator_id: id of the laminator.

        :raises LaminatorNotFound: if there is no laminator.

        :return: the Laminator result.
        """
        row = self._session.get(LaminatorRow, laminator_id.value)
        if row is None:
            raise LaminatorNotFound("take", laminator_id)
        return _laminator_from_row(laminator_id, row)

    def take_all(self) -> tuple[Laminator, ...]:
        """Returns every stored laminator.

        :return: the tuple[Laminator, ...] result.
        """
        stmt = select(LaminatorRow).order_by(LaminatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            _laminator_from_row(LaminatorID(row.id), row) for row in rows
        )

    def next_id(self) -> LaminatorID:
        """Returns the next laminator id from the store sequence.

        :return: the LaminatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('laminator_id_seq')"),
        ).scalar_one()
        return LaminatorID(int(value))

    def save(self, laminator: Laminator) -> None:
        """Stores the laminator under its id.

        :param laminator:

        :raises LaminatorIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                LaminatorRow(
                    id=laminator.id.value,
                    name=laminator.name,
                    startup=laminator.startup.amount,
                    kind=laminator.kind.value,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise LaminatorIdOccupied("save", laminator.id) from exc

    def replace(self, laminator: Laminator) -> None:
        """Overwrites non-id fields of an existing laminator.

        :param laminator:

        :raises LaminatorNotFound: if there is no laminator with this id.
        """
        row = self._session.get(LaminatorRow, laminator.id.value)
        if row is None:
            raise LaminatorNotFound("replace", laminator.id)
        row.name = laminator.name
        row.startup = laminator.startup.amount
        row.kind = laminator.kind.value
        self._session.flush()

    def delete(self, laminator_id: LaminatorID) -> None:
        """Removes the laminator with this id.

        :param laminator_id:

        :raises LaminatorNotFound: if there is no laminator.
        """
        row = self._session.get(LaminatorRow, laminator_id.value)
        if row is None:
            raise LaminatorNotFound("delete", laminator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, LaminatorInUse(laminator_id))


def _laminator_from_row(laminator_id: LaminatorID, row: LaminatorRow) -> Laminator:
    """Maps a storage row to a domain laminator."""
    return LaminatorFactory.rehydrate(
        laminator_id,
        row.name,
        Money(row.startup),
        LaminateKind(row.kind),
    )