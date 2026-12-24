"""SQL implementation of ``GlueRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.glue.factory import GlueFactory
from backend.new_core.materials.glue import GlueIdOccupied, GlueNotFound, GlueInUse
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.materials.glue.tables import GlueRow


__all__ = ["SqlGlueRepository"]


class SqlGlueRepository:
    """Loads and stores glues in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, entity_id: GlueID) -> Glue:
        """Returns the row with this id.

        :param entity_id: id of the row.

        :raises GlueNotFound: if there is no row.

        :return: the Glue result.
        """
        row = self._session.get(GlueRow, entity_id.value)
        if row is None:
            raise GlueNotFound("take", entity_id)
        return self._from_row(entity_id, row)

    def take_all(self) -> tuple[Glue, ...]:
        """Returns every stored row.

        :return: the tuple[Glue, ...] result.
        """
        stmt = select(GlueRow).order_by(GlueRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(self._from_row(GlueID(row.id), row) for row in rows)

    def next_id(self) -> GlueID:
        """Returns the next id from the store sequence.

        :return: the GlueID result.
        """
        value = self._session.execute(
            text("SELECT nextval('glue_id_seq')"),
        ).scalar_one()
        return GlueID(int(value))

    def save(self, entity: Glue) -> None:
        """Stores the row under its id.

        :param entity:

        :raises GlueIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                GlueRow(
                    id=entity.id.value,
                    name=entity.name,
                    price=entity.price.amount,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise GlueIdOccupied("save", entity.id) from exc

    def replace(self, entity: Glue) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises GlueNotFound: if there is no row with this id.
        """
        row = self._session.get(GlueRow, entity.id.value)
        if row is None:
            raise GlueNotFound("replace", entity.id)
        row.name = entity.name
        row.price = entity.price.amount
        self._session.flush()

    def delete(self, entity_id: GlueID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises GlueNotFound: if there is no row.
        """
        row = self._session.get(GlueRow, entity_id.value)
        if row is None:
            raise GlueNotFound("delete", entity_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, GlueInUse(entity_id))

    @staticmethod
    def _from_row(entity_id: GlueID, row: GlueRow) -> Glue:
        """Maps a storage row to a domain entity.

        :param entity_id: id of the row.
        :param row: the row.

        :return: the Glue result.
        """
        return GlueFactory.rehydrate(
            entity_id,
            row.name,
            Money(row.price),
        )
