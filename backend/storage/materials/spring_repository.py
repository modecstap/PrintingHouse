"""SQL implementation of ``SpringRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring_repository import SpringNotFound
from backend.new_core.values.money import Money
from backend.storage.materials.tables import SpringRow


__all__ = ["SqlSpringRepository"]

_PLACEHOLDER_ID = SpringID(0)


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

    def add(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
    ) -> SpringID:
        """Inserts a new spring; the database assigns the id.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.

        :raises InvalidInput: when fields disagree with ``kind``.

        :return: the SpringID result.
        """
        new_id = int(
            self._session.execute(
                text("SELECT nextval('spring_id_seq')"),
            ).scalar_one(),
        )
        if kind is SpringKind.BOBBIN:
            if length is not None:
                raise InvalidInput(
                    subject="BobbinSpring",
                    reason="у бабины не должно быть длины",
                )
            validated = BobbinSpring(_PLACEHOLDER_ID, name, price)
            row = SpringRow(
                id=new_id,
                name=validated.name,
                price=validated.price.amount,
                kind=kind.value,
                length=None,
            )
        else:
            if length is None:
                raise InvalidInput(
                    subject="StripSpring",
                    reason="у полоски должна быть длина",
                )
            validated = StripSpring(
                _PLACEHOLDER_ID,
                name,
                price,
                length=length,
            )
            row = SpringRow(
                id=new_id,
                name=validated.name,
                price=validated.price.amount,
                kind=kind.value,
                length=validated.length,
            )
        self._session.add(row)
        self._session.flush()
        return SpringID(row.id)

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


def _spring_from_row(spring_id: SpringID, row: SpringRow) -> Spring:
    """Maps a storage row to a domain spring.

    :param spring_id: id of the spring.
    :param row: the row.

    :return: ``BobbinSpring`` or ``StripSpring``.
    """
    price = Money(row.price)
    if row.kind == SpringKind.BOBBIN.value:
        return BobbinSpring(spring_id, row.name, price)
    if row.length is None:
        raise InvalidInput(
            subject="StripSpring",
            reason="у полоски должна быть длина",
        )
    return StripSpring(spring_id, row.name, price, length=row.length)