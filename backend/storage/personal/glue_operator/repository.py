"""SQL implementation of ``GlueOperatorRepository``."""

from __future__ import annotations

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.new_core.personal.glue_operator import (
    GlueOperator,
    GlueOperatorID,
)
from backend.new_core.personal.glue_operator.factory import GlueOperatorFactory
from backend.new_core.personal.glue_operator import (
    GlueOperatorIdOccupied,
    GlueOperatorNotFound, GlueOperatorInUse
)
from backend.new_core.values import Money
from backend.storage.foreign_key import flush_or_raise_in_use
from backend.storage.personal import save_operator_row, replace_operator_row
from backend.storage.personal.glue_operator.tables import GlueOperatorRow


__all__ = ["SqlGlueOperatorRepository"]


class SqlGlueOperatorRepository:
    """Loads and stores glue_operators in PostgreSQL."""

    def __init__(self, session: Session) -> None:
        """Initializes this instance.

        :param session: database session.
        """
        self._session = session

    def take(self, operator_id: GlueOperatorID) -> GlueOperator:
        """Returns the operator with this id.

        :param operator_id: id of the operator.

        :raises GlueOperatorNotFound: if there is no operator.

        :return: the GlueOperator result.
        """
        row = self._session.get(GlueOperatorRow, operator_id.value)
        if row is None:
            raise GlueOperatorNotFound("take", operator_id)
        return SqlGlueOperatorRepository._from_row(operator_id, row)

    def take_all(self) -> tuple[GlueOperator, ...]:
        """Returns every stored operator.

        :return: the tuple[GlueOperator, ...] result.
        """
        stmt = select(GlueOperatorRow).order_by(GlueOperatorRow.id)
        rows = self._session.execute(stmt).scalars().all()
        return tuple(
            SqlGlueOperatorRepository._from_row(GlueOperatorID(row.id), row)
            for row in rows
        )

    def next_id(self) -> GlueOperatorID:
        """Returns the next operator id from the store sequence.

        :return: the GlueOperatorID result.
        """
        value = self._session.execute(
            text("SELECT nextval('glue_operator_id_seq')"),
        ).scalar_one()
        return GlueOperatorID(int(value))

    def save(self, operator: GlueOperator) -> None:
        """Stores the operator under its id.

        :param operator:

        :raises GlueOperatorIdOccupied: if that id is already stored.
        """
        save_operator_row(
            self._session,
            GlueOperatorRow(
                id=operator.id.value,
                name=operator.name,
                salary_by_operation=operator.salary_by_operation.amount,
            ),
            operator.id,
            GlueOperatorIdOccupied,
        )

    def replace(self, operator: GlueOperator) -> None:
        """Overwrites non-id fields of an existing operator.

        :param operator:

        :raises GlueOperatorNotFound: if there is no operator with this id.
        """
        replace_operator_row(
            self._session,
            self._session.get(GlueOperatorRow, operator.id.value),
            operator,
            GlueOperatorNotFound,
        )

    def delete(self, operator_id: GlueOperatorID) -> None:
        """Removes the operator with this id.

        :param operator_id:

        :raises GlueOperatorNotFound: if there is no operator.
        """
        row = self._session.get(GlueOperatorRow, operator_id.value)
        if row is None:
            raise GlueOperatorNotFound("delete", operator_id)
        self._session.delete(row)
        flush_or_raise_in_use(self._session, GlueOperatorInUse(operator_id))

    @staticmethod
    def _from_row(operator_id: GlueOperatorID, row: GlueOperatorRow) -> GlueOperator:
        """Maps a storage row to a domain entity.

        :param operator_id: id of the row.
        :param row: the row.

        :return: the GlueOperator result.
        """
        return GlueOperatorFactory.rehydrate(
            operator_id,
            row.name,
            Money(row.salary_by_operation),
        )

