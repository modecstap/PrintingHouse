"""SQL implementation of ``SpringRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring import (
    SpringIdOccupied,
    SpringNotFound, SpringInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.materials.spring.tables import SpringRow


__all__ = ["SqlSpringRepository"]


class SqlSpringRepository:
    """Loads and stores springs in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, spring_id: SpringID) -> Spring:
        """Returns the spring with this id.

        :param spring_id: id of the spring.

        :raises SpringNotFound: if there is no spring.

        :return: the Spring result.
        """
        row = self._session.get(SpringRow, spring_id.value)
        if row is None:
            raise SpringNotFound("take", spring_id)
        return _spring_from_row(spring_id, row)

    def take_all(self) -> tuple[Spring, ...]:
        """Returns every stored spring.

        :return: the tuple[Spring, ...] result.
        """
        stmt = select(SpringRow).order_by(SpringRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            _spring_from_row(SpringID(row.id), row) for row in rows
        )

    def next_id(self) -> SpringID:
        """Returns the next spring id from the store sequence.

        :return: the SpringID result.
        """
        value = self._session.execute(
            text("SELECT nextval('spring_id_seq')"),
        ).scalar_one()
        return SpringID(int(value))

    def save(self, spring: BobbinSpring | StripSpring) -> None:
        """Stores the spring under its id.

        :param spring:

        :raises SpringIdOccupied: if that id is already stored.
        """
        try:
            if isinstance(spring, BobbinSpring):
                row = SpringRow(
                    id=spring.id.value,
                    name=spring.name,
                    price=spring.price.amount,
                    kind=SpringKind.BOBBIN.value,
                    length=None,
                    diameter=spring.diameter,
                )
            else:
                row = SpringRow(
                    id=spring.id.value,
                    name=spring.name,
                    price=spring.price.amount,
                    kind=SpringKind.STRIP.value,
                    length=spring.length,
                    diameter=spring.diameter,
                )
            self._session.add(row)
            self._session.flush()
        except IntegrityError as exc:
            raise SpringIdOccupied("save", spring.id) from exc

    def replace(self, spring: BobbinSpring | StripSpring) -> None:
        """Overwrites non-id fields of an existing spring.

        :param spring:

        :raises SpringNotFound: if there is no spring with this id.
        """
        row = self._session.get(SpringRow, spring.id.value)
        if row is None:
            raise SpringNotFound("replace", spring.id)
        row.name = spring.name
        row.price = spring.price.amount
        if isinstance(spring, BobbinSpring):
            row.kind = SpringKind.BOBBIN.value
            row.length = None
        else:
            row.kind = SpringKind.STRIP.value
            row.length = spring.length
        row.diameter = spring.diameter
        self._session.flush()

    def delete(self, spring_id: SpringID) -> None:
        """Removes the spring with this id.

        :param spring_id:

        :raises SpringNotFound: if there is no spring.
        """
        row = self._session.get(SpringRow, spring_id.value)
        if row is None:
            raise SpringNotFound("delete", spring_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, SpringInUse(spring_id))


def _spring_from_row(spring_id: SpringID, row: SpringRow) -> Spring:
    """Maps a storage row to a domain spring.

    :param spring_id: id of the spring.
    :param row: the row.

    :return: ``BobbinSpring`` or ``StripSpring``.
    """
    price = Money(row.price)
    if row.kind == SpringKind.BOBBIN.value:
        return BobbinSpring(spring_id, row.name, price, row.diameter)
    if row.length is None:
        raise InvalidInput(
            subject="StripSpring",
            reason="у полоски должна быть длина",
        )
    return StripSpring(
        spring_id,
        row.name,
        price,
        length=row.length,
        diameter=row.diameter,
    )