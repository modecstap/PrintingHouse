"""SQL implementation of ``StapleBinderRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder.factory import StapleBinderFactory
from backend.new_core.equipment.staple_binder import StapleBinderIdOccupied, StapleBinderNotFound, StapleBinderInUse
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.equipment.staple_binder.tables import StapleBinderRow


__all__ = ["SqlStapleBinderRepository"]


class SqlStapleBinderRepository:
    """Loads and stores staple_binders in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, entity_id: StapleBinderID) -> StapleBinder:
        """Returns the row with this id.

        :param entity_id: id of the row.

        :raises StapleBinderNotFound: if there is no row.

        :return: the StapleBinder result.
        """
        row = self._session.get(StapleBinderRow, entity_id.value)
        if row is None:
            raise StapleBinderNotFound("take", entity_id)
        return self._from_row(entity_id, row)

    def take_all(self) -> tuple[StapleBinder, ...]:
        """Returns every stored row.

        :return: the tuple[StapleBinder, ...] result.
        """
        stmt = select(StapleBinderRow).order_by(StapleBinderRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._from_row(StapleBinderID(row.id), row)
            for row in rows
        )

    def next_id(self) -> StapleBinderID:
        """Returns the next id from the store sequence.

        :return: the StapleBinderID result.
        """
        value = self._session.execute(
            text("SELECT nextval('staple_binder_id_seq')"),
        ).scalar_one()
        return StapleBinderID(int(value))

    def save(self, entity: StapleBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises StapleBinderIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                StapleBinderRow(
                    id=entity.id.value,
                    name=entity.name,
                    startup=entity.startup.amount,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise StapleBinderIdOccupied("save", entity.id) from exc

    def replace(self, entity: StapleBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises StapleBinderNotFound: if there is no row with this id.
        """
        row = self._session.get(StapleBinderRow, entity.id.value)
        if row is None:
            raise StapleBinderNotFound("replace", entity.id)
        row.name = entity.name
        row.startup = entity.startup.amount
        self._session.flush()

    def delete(self, entity_id: StapleBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises StapleBinderNotFound: if there is no row.
        """
        row = self._session.get(StapleBinderRow, entity_id.value)
        if row is None:
            raise StapleBinderNotFound("delete", entity_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, StapleBinderInUse(entity_id))

    @staticmethod
    def _from_row(entity_id: StapleBinderID, row: StapleBinderRow) -> StapleBinder:
        """Maps a storage row to a domain entity.

        :param entity_id: id of the row.
        :param row: the row.

        :return: the StapleBinder result.
        """
        return StapleBinderFactory.rehydrate(
            entity_id,
            row.name,
            Money(row.startup),
        )
