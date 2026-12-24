"""SQL implementation of ``StapleOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.staple_operator import (
    StapleOperator,
    StapleOperatorID,
)
from backend.new_core.personal.staple_operator.factory import StapleOperatorFactory
from backend.new_core.personal.staple_operator import (
    StapleOperatorIdOccupied,
    StapleOperatorNotFound, StapleOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.staple_operator.tables import StapleOperatorRow


__all__ = ["SqlStapleOperatorRepository"]


class SqlStapleOperatorRepository:
    """Loads and stores staple_operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: StapleOperatorID) -> StapleOperator:
        """Returns the operator with this id.

        :param operator_id: id of the operator.

        :raises StapleOperatorNotFound: if there is no operator.

        :return: the StapleOperator result.
        """
        row = self._session.get(StapleOperatorRow, operator_id.value)
        if row is None:
            raise StapleOperatorNotFound("take", operator_id)
        return SqlStapleOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[StapleOperator, ...]:
        """Returns every stored operator.

        :return: the tuple[StapleOperator, ...] result.
        """
        stmt = select(StapleOperatorRow).order_by(StapleOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlStapleOperatorRepository._from_row(StapleOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> StapleOperatorID:
        """Returns the next operator id from the store sequence.

        :return: the StapleOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('staple_operator_id_seq')"),
        ).scalar_one()
        return StapleOperatorID(int(value))

    def save(self, operator: StapleOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises StapleOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            StapleOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            StapleOperatorIdOccupied,
        )

    def replace(self, operator: StapleOperator) -> None:
        """Overwrites non-id fields of an existing operator.

        :param operator:

        :raises StapleOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(StapleOperatorRow, operator.id.value),
            operator,
            StapleOperatorNotFound,
        )

    def delete(self, operator_id: StapleOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises StapleOperatorNotFound: if there is no operator.
        """
        row = self._session.get(StapleOperatorRow, operator_id.value)
        if row is None:
            raise StapleOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, StapleOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: StapleOperatorID, row: StapleOperatorRow) -> StapleOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the StapleOperator result.
        """
        return StapleOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

