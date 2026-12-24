"""SQL implementation of ``StapleRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.materials.staple.factory import StapleFactory
from backend.new_core.materials.staple import StapleIdOccupied, StapleNotFound, StapleInUse
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.materials.staple.tables import StapleRow


__all__ = ["SqlStapleRepository"]


class SqlStapleRepository:
    """Loads and stores staples in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, entity_id: StapleID) -> Staple:
        """Returns the row with this id.

        :param entity_id: id of the row.

        :raises StapleNotFound: if there is no row.

        :return: the Staple result.
        """
        row = self._session.get(StapleRow, entity_id.value)
        if row is None:
            raise StapleNotFound("take", entity_id)
        return self._from_row(entity_id, row)

    def take_all(self) -> tuple[Staple, ...]:
        """Returns every stored row.

        :return: the tuple[Staple, ...] result.
        """
        stmt = select(StapleRow).order_by(StapleRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(self._from_row(StapleID(row.id), row) for row in rows)

    def next_id(self) -> StapleID:
        """Returns the next id from the store sequence.

        :return: the StapleID result.
        """
        value = self._session.execute(
            text("SELECT nextval('staple_id_seq')"),
        ).scalar_one()
        return StapleID(int(value))

    def save(self, entity: Staple) -> None:
        """Stores the row under its id.

        :param entity:

        :raises StapleIdOccupied: if that id is already stored.
        """
        try:
            self._session.add(
                StapleRow(
                    id=entity.id.value,
                    name=entity.name,
                    price=entity.price.amount,
                ),
            )
            self._session.flush()
        except IntegrityError as exc:
            raise StapleIdOccupied("save", entity.id) from exc

    def replace(self, entity: Staple) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises StapleNotFound: if there is no row with this id.
        """
        row = self._session.get(StapleRow, entity.id.value)
        if row is None:
            raise StapleNotFound("replace", entity.id)
        row.name = entity.name
        row.price = entity.price.amount
        self._session.flush()

    def delete(self, entity_id: StapleID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises StapleNotFound: if there is no row.
        """
        row = self._session.get(StapleRow, entity_id.value)
        if row is None:
            raise StapleNotFound("delete", entity_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, StapleInUse(entity_id))

    @staticmethod
    def _from_row(entity_id: StapleID, row: StapleRow) -> Staple:
        """Maps a storage row to a domain entity.

        :param entity_id: id of the row.
        :param row: the row.

        :return: the Staple result.
        """
        return StapleFactory.rehydrate(
            entity_id,
            row.name,
            Money(row.price),
        )
