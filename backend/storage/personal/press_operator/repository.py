"""SQL implementation of ``PressOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.personal.press_operator.factory import PressOperatorFactory
from backend.new_core.personal.press_operator import (
    PressOperatorIdOccupied,
    PressOperatorNotFound, PressOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.press_operator.tables import PressOperatorRow


__all__ = ["SqlPressOperatorRepository"]

class SqlPressOperatorRepository:
    """Loads and stores press operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: PressOperatorID) -> PressOperator:
        """Returns the press operator with this id.

        :param operator_id: id of the operator.

        :raises PressOperatorNotFound: if there is no operator.

        :return: the PressOperator result.
        """
        row = self._session.get(PressOperatorRow, operator_id.value)
        if row is None:
            raise PressOperatorNotFound("take", operator_id)
        return SqlPressOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[PressOperator, ...]:
        """Returns every stored press operator.

        :return: the tuple[PressOperator, ...] result.
        """
        stmt = select(PressOperatorRow).order_by(PressOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlPressOperatorRepository._from_row(PressOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> PressOperatorID:
        """Returns the next press operator id from the store sequence.

        :return: the PressOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('press_operator_id_seq')"),
        ).scalar_one()
        return PressOperatorID(int(value))

    def save(self, operator: PressOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises PressOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            PressOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            PressOperatorIdOccupied,
        )

    def replace(self, operator: PressOperator) -> None:
        """Overwrites non-id fields of an existing press operator.

        :param operator:

        :raises PressOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(PressOperatorRow, operator.id.value),
            operator,
            PressOperatorNotFound,
        )

    def delete(self, operator_id: PressOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises PressOperatorNotFound: if there is no operator.
        """
        row = self._session.get(PressOperatorRow, operator_id.value)
        if row is None:
            raise PressOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, PressOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: PressOperatorID, row: PressOperatorRow) -> PressOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the PressOperator result.
        """
        return PressOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

