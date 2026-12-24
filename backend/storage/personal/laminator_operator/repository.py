"""SQL implementation of ``LaminatorOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator.factory import LaminatorOperatorFactory
from backend.new_core.personal.laminator_operator import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound, LaminatorOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.laminator_operator.tables import LaminatorOperatorRow


__all__ = ["SqlLaminatorOperatorRepository"]

class SqlLaminatorOperatorRepository:
    """Loads and stores laminator operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: LaminatorOperatorID) -> LaminatorOperator:
        """Returns the laminator operator with this id.

        :param operator_id: id of the operator.

        :raises LaminatorOperatorNotFound: if there is no operator.

        :return: the LaminatorOperator result.
        """
        row = self._session.get(LaminatorOperatorRow, operator_id.value)
        if row is None:
            raise LaminatorOperatorNotFound("take", operator_id)
        return SqlLaminatorOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[LaminatorOperator, ...]:
        """Returns every stored laminator operator.

        :return: the tuple[LaminatorOperator, ...] result.
        """
        stmt = select(LaminatorOperatorRow).order_by(LaminatorOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlLaminatorOperatorRepository._from_row(LaminatorOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> LaminatorOperatorID:
        """Returns the next laminator operator id from the store sequence.

        :return: the LaminatorOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('laminator_operator_id_seq')"),
        ).scalar_one()
        return LaminatorOperatorID(int(value))

    def save(self, operator: LaminatorOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises LaminatorOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            LaminatorOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            LaminatorOperatorIdOccupied,
        )

    def replace(self, operator: LaminatorOperator) -> None:
        """Overwrites non-id fields of an existing laminator operator.

        :param operator:

        :raises LaminatorOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(LaminatorOperatorRow, operator.id.value),
            operator,
            LaminatorOperatorNotFound,
        )

    def delete(self, operator_id: LaminatorOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises LaminatorOperatorNotFound: if there is no operator.
        """
        row = self._session.get(LaminatorOperatorRow, operator_id.value)
        if row is None:
            raise LaminatorOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, LaminatorOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: LaminatorOperatorID, row: LaminatorOperatorRow) -> LaminatorOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the LaminatorOperator result.
        """
        return LaminatorOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

