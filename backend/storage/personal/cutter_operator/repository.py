"""SQL implementation of ``CutterOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.cutter_operator.factory import CutterOperatorFactory
from backend.new_core.personal.cutter_operator import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound, CutterOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.cutter_operator.tables import CutterOperatorRow


__all__ = ["SqlCutterOperatorRepository"]

class SqlCutterOperatorRepository:
    """Loads and stores cutter operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: CutterOperatorID) -> CutterOperator:
        """Returns the cutter operator with this id.

        :param operator_id: id of the operator.

        :raises CutterOperatorNotFound: if there is no operator.

        :return: the CutterOperator result.
        """
        row = self._session.get(CutterOperatorRow, operator_id.value)
        if row is None:
            raise CutterOperatorNotFound("take", operator_id)
        return SqlCutterOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[CutterOperator, ...]:
        """Returns every stored cutter operator.

        :return: the tuple[CutterOperator, ...] result.
        """
        stmt = select(CutterOperatorRow).order_by(CutterOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlCutterOperatorRepository._from_row(CutterOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> CutterOperatorID:
        """Returns the next cutter operator id from the store sequence.

        :return: the CutterOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('cutter_operator_id_seq')"),
        ).scalar_one()
        return CutterOperatorID(int(value))

    def save(self, operator: CutterOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises CutterOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            CutterOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            CutterOperatorIdOccupied,
        )

    def replace(self, operator: CutterOperator) -> None:
        """Overwrites non-id fields of an existing cutter operator.

        :param operator:

        :raises CutterOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(CutterOperatorRow, operator.id.value),
            operator,
            CutterOperatorNotFound,
        )

    def delete(self, operator_id: CutterOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises CutterOperatorNotFound: if there is no operator.
        """
        row = self._session.get(CutterOperatorRow, operator_id.value)
        if row is None:
            raise CutterOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, CutterOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: CutterOperatorID, row: CutterOperatorRow) -> CutterOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the CutterOperator result.
        """
        return CutterOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

