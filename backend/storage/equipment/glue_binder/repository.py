"""SQL implementation of ``GlueBinderRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.equipment.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.glue_binder.factory import GlueBinderFactory
from backend.new_core.equipment.glue_binder import GlueBinderIdOccupied, GlueBinderNotFound, GlueBinderInUse
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.equipment.glue_binder.tables import GlueBinderRow


__all__ = ["SqlGlueBinderRepository"]


class SqlGlueBinderRepository:
    """Loads and stores glue_binders in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, entity_id: GlueBinderID) -> GlueBinder:
        """Returns the row with this id.

        :param entity_id: id of the row.

        :raises GlueBinderNotFound: if there is no row.

        :return: the GlueBinder result.
        """
        row = self._session.get(GlueBinderRow, entity_id.value)
        if row is None:
            raise GlueBinderNotFound("take", entity_id)
        return self._from_row(entity_id, row)

    def take_all(self) -> tuple[GlueBinder, ...]:
        """Returns every stored row.

        :return: the tuple[GlueBinder, ...] result.
        """
        stmt = select(GlueBinderRow).order_by(GlueBinderRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            self._from_row(GlueBinderID(row.id), row)
            for row in rows
        )

    def next_id(self) -> GlueBinderID:
        """Returns the next id from the store sequence.

        :return: the GlueBinderID result.
        """
        value = self._session.execute(
            text("SELECT nextval('glue_binder_id_seq')"),
        ).scalar_one()
        return GlueBinderID(int(value))

    def save(self, entity: GlueBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises GlueBinderIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                GlueBinderRow(
                    id=entity.id.value,
                    name=entity.name,
                    startup=entity.startup.amount,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise GlueBinderIdOccupied("save", entity.id) from exc

    def replace(self, entity: GlueBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises GlueBinderNotFound: if there is no row with this id.
        """
        row = self._session.get(GlueBinderRow, entity.id.value)
        if row is None:
            raise GlueBinderNotFound("replace", entity.id)
        row.name = entity.name
        row.startup = entity.startup.amount
        self._session.flush()

    def delete(self, entity_id: GlueBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises GlueBinderNotFound: if there is no row.
        """
        row = self._session.get(GlueBinderRow, entity_id.value)
        if row is None:
            raise GlueBinderNotFound("delete", entity_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, GlueBinderInUse(entity_id))

    @staticmethod
    def _from_row(entity_id: GlueBinderID, row: GlueBinderRow) -> GlueBinder:
        """Maps a storage row to a domain entity.

        :param entity_id: id of the row.
        :param row: the row.

        :return: the GlueBinder result.
        """
        return GlueBinderFactory.rehydrate(
            entity_id,
            row.name,
            Money(row.startup),
        )
