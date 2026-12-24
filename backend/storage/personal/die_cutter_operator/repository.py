"""SQL implementation of ``DieCutterOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator.factory import DieCutterOperatorFactory
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound, DieCutterOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.die_cutter_operator.tables import DieCutterOperatorRow


__all__ = ["SqlDieCutterOperatorRepository"]

class SqlDieCutterOperatorRepository:
    """Loads and stores die cutter operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: DieCutterOperatorID) -> DieCutterOperator:
        """Returns the die cutter operator with this id.

        :param operator_id: id of the operator.

        :raises DieCutterOperatorNotFound: if there is no operator.

        :return: the DieCutterOperator result.
        """
        row = self._session.get(DieCutterOperatorRow, operator_id.value)
        if row is None:
            raise DieCutterOperatorNotFound("take", operator_id)
        return SqlDieCutterOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[DieCutterOperator, ...]:
        """Returns every stored die-cut operator.

        :return: the tuple[DieCutterOperator, ...] result.
        """
        stmt = select(DieCutterOperatorRow).order_by(DieCutterOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlDieCutterOperatorRepository._from_row(DieCutterOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> DieCutterOperatorID:
        """Returns the next die cutter operator id from the store sequence.

        :return: the DieCutterOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('die_cutter_operator_id_seq')"),
        ).scalar_one()
        return DieCutterOperatorID(int(value))

    def save(self, operator: DieCutterOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises DieCutterOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            DieCutterOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            DieCutterOperatorIdOccupied,
        )

    def replace(self, operator: DieCutterOperator) -> None:
        """Overwrites non-id fields of an existing die-cut operator.

        :param operator:

        :raises DieCutterOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(DieCutterOperatorRow, operator.id.value),
            operator,
            DieCutterOperatorNotFound,
        )

    def delete(self, operator_id: DieCutterOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises DieCutterOperatorNotFound: if there is no operator.
        """
        row = self._session.get(DieCutterOperatorRow, operator_id.value)
        if row is None:
            raise DieCutterOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, DieCutterOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: DieCutterOperatorID, row: DieCutterOperatorRow) -> DieCutterOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the DieCutterOperator result.
        """
        return DieCutterOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

