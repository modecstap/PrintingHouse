"""SQL implementation of ``SpiralOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.spiral_operator import (
    SpiralOperator,
    SpiralOperatorID,
)
from backend.new_core.personal.spiral_operator.factory import SpiralOperatorFactory
from backend.new_core.personal.spiral_operator import (
    SpiralOperatorIdOccupied,
    SpiralOperatorNotFound, SpiralOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.spiral_operator.tables import SpiralOperatorRow


__all__ = ["SqlSpiralOperatorRepository"]


class SqlSpiralOperatorRepository:
    """Loads and stores spiral_operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: SpiralOperatorID) -> SpiralOperator:
        """Returns the operator with this id.

        :param operator_id: id of the operator.

        :raises SpiralOperatorNotFound: if there is no operator.

        :return: the SpiralOperator result.
        """
        row = self._session.get(SpiralOperatorRow, operator_id.value)
        if row is None:
            raise SpiralOperatorNotFound("take", operator_id)
        return SqlSpiralOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[SpiralOperator, ...]:
        """Returns every stored operator.

        :return: the tuple[SpiralOperator, ...] result.
        """
        stmt = select(SpiralOperatorRow).order_by(SpiralOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlSpiralOperatorRepository._from_row(SpiralOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> SpiralOperatorID:
        """Returns the next operator id from the store sequence.

        :return: the SpiralOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('spiral_operator_id_seq')"),
        ).scalar_one()
        return SpiralOperatorID(int(value))

    def save(self, operator: SpiralOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises SpiralOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            SpiralOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            SpiralOperatorIdOccupied,
        )

    def replace(self, operator: SpiralOperator) -> None:
        """Overwrites non-id fields of an existing operator.

        :param operator:

        :raises SpiralOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(SpiralOperatorRow, operator.id.value),
            operator,
            SpiralOperatorNotFound,
        )

    def delete(self, operator_id: SpiralOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises SpiralOperatorNotFound: if there is no operator.
        """
        row = self._session.get(SpiralOperatorRow, operator_id.value)
        if row is None:
            raise SpiralOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, SpiralOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: SpiralOperatorID, row: SpiralOperatorRow) -> SpiralOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the SpiralOperator result.
        """
        return SpiralOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

