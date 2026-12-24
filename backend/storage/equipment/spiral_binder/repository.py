"""SQL implementation of ``SpiralBinderRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.equipment.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.spiral_binder.factory import SpiralBinderFactory
from backend.new_core.equipment.spiral_binder import SpiralBinderIdOccupied, SpiralBinderNotFound, SpiralBinderInUse
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.equipment.spiral_binder.tables import SpiralBinderRow


__all__ = ["SqlSpiralBinderRepository"]


class SqlSpiralBinderRepository:
    """Loads and stores spiral_binders in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, entity_id: SpiralBinderID) -> SpiralBinder:
        """Returns the row with this id.

        :param entity_id: id of the row.

        :raises SpiralBinderNotFound: if there is no row.

        :return: the SpiralBinder result.
        """
        row = self._session.get(SpiralBinderRow, entity_id.value)
        if row is None:
            raise SpiralBinderNotFound("take", entity_id)
        return self._from_row(entity_id, row)

    def take_all(self) -> tuple[SpiralBinder, ...]:
        """Returns every stored row.

        :return: the tuple[SpiralBinder, ...] result.
        """
        stmt = select(SpiralBinderRow).order_by(SpiralBinderRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._from_row(SpiralBinderID(row.id), row)
            for row in rows
        )

    def next_id(self) -> SpiralBinderID:
        """Returns the next id from the store sequence.

        :return: the SpiralBinderID result.
        """
        value = self._session.execute(
            text("SELECT nextval('spiral_binder_id_seq')"),
        ).scalar_one()
        return SpiralBinderID(int(value))

    def save(self, entity: SpiralBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises SpiralBinderIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                SpiralBinderRow(
                    id=entity.id.value,
                    name=entity.name,
                    startup=entity.startup.amount,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise SpiralBinderIdOccupied("save", entity.id) from exc

    def replace(self, entity: SpiralBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises SpiralBinderNotFound: if there is no row with this id.
        """
        row = self._session.get(SpiralBinderRow, entity.id.value)
        if row is None:
            raise SpiralBinderNotFound("replace", entity.id)
        row.name = entity.name
        row.startup = entity.startup.amount
        self._session.flush()

    def delete(self, entity_id: SpiralBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises SpiralBinderNotFound: if there is no row.
        """
        row = self._session.get(SpiralBinderRow, entity_id.value)
        if row is None:
            raise SpiralBinderNotFound("delete", entity_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, SpiralBinderInUse(entity_id))

    @staticmethod
    def _from_row(entity_id: SpiralBinderID, row: SpiralBinderRow) -> SpiralBinder:
        """Maps a storage row to a domain entity.

        :param entity_id: id of the row.
        :param row: the row.

        :return: the SpiralBinder result.
        """
        return SpiralBinderFactory.rehydrate(
            entity_id,
            row.name,
            Money(row.startup),
        )
