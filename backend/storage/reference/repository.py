"""SQL implementation of ``ReferenceRepository``."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.order.order import OrderID
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceNotFound,
)
from backend.storage.reference.tables import OrderReferenceRow


__all__ = ["SqlReferenceRepository"]

class SqlReferenceRepository:
    """Persists named order references in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def all(self) -> tuple[Reference, ...]:
        """Returns every stored reference.

        :return: the tuple[Reference, ...] result.
        """
        stmt = select(OrderReferenceRow).order_by(OrderReferenceRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            Reference(
                name=row.name,
                description=row.description,
                order_id=OrderID(row.order_id),
            )
            for row in rows
        )

    def new(self, reference: Reference) -> None:
        """Inserts a new row or rejects a duplicate triple.

        :param reference: the reference value.

        :raises ReferenceAlreadyExists: if a matching row already exists.
        """
        if self._matching_row(reference) is not None:
            raise ReferenceAlreadyExists(reference)
        self._session.add(
            OrderReferenceRow(
                name=reference.name,
                description=reference.description,
                order_id=reference.order_id.value,
            ),
        )
        self._session.flush()

    def delete(self, reference: Reference) -> None:
        """Removes the row matching this reference value.

        :param reference:

        :raises ReferenceNotFound: if there is no matching row.
        """
        row = self._matching_row(reference)
        if row is None:
            raise ReferenceNotFound("delete", reference)
        self._session.delete(row)

    def _matching_row(self, reference: Reference) -> OrderReferenceRow | None:
        """Handles matching row.

        :param reference: the reference.

        :return: the OrderReferenceRow result or None.
        """
        stmt = (
            select(OrderReferenceRow)
            .where(
                OrderReferenceRow.name == reference.name,
                OrderReferenceRow.description == reference.description,
                OrderReferenceRow.order_id == reference.order_id.value,
            )
            .limit(1)
        )
        return self._session.execute(stmt).scalars().first()