"""Cutter operator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.cutter_operator.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.cutter_operator.factory import CutterOperatorFactory
from backend.new_core.personal.cutter_operator.repository import CutterOperatorRepository
from backend.new_core.values import Money


__all__ = ["CutterOperatorCatalog"]


class CutterOperatorCatalog:
    """Loads and edits cutter operators."""

    def __init__(
        self,
        cutter_operators: CutterOperatorRepository,
        cutter_operator_factory: CutterOperatorFactory,
    ) -> None:
        """Remembers the cutter operator store.

        :param cutter_operators: the cutter operators.
        :param cutter_operator_factory: the cutter operator factory.
        """
        self._cutter_operators = cutter_operators
        self._cutter_operator_factory = cutter_operator_factory

    def cutter_operators(self) -> tuple[CutterOperator, ...]:
        """Returns every cutter operator.

        :return: the tuple[CutterOperator, ...] result.
        """
        return self._cutter_operators.take_all()

    def cutter_operator(self, operator_id: CutterOperatorID) -> CutterOperator:
        """Returns one cutter operator.

        :param operator_id: id of the operator.

        :raises CutterOperatorNotFound: if there is no operator.

        :return: the CutterOperator result.
        """
        return self._cutter_operators.take(operator_id)

    def create_cutter_operator(
        self,
        name: str,
        salary_by_operation: Money,
    ) -> CutterOperatorID:
        """Inserts a new cutter operator; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the CutterOperatorID result.
        """
        operator = self._cutter_operator_factory.new(
            name, salary_by_operation)
        self._cutter_operators.save(operator)
        return operator.id

    def replace_cutter_operator(
        self,
        operator_id: CutterOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param operator_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises CutterOperatorNotFound: if there is no row with this id.
        """
        entity = self._cutter_operators.take(operator_id)
        entity.replace(name, salary_by_operation)
        self._cutter_operators.replace(entity)

    def delete_cutter_operator(self, operator_id: CutterOperatorID) -> None:
        """Removes a cutter operator.

        :param operator_id:

        :raises CutterOperatorNotFound: if there is no operator.
        :raises CutterOperatorInUse: if another row still references this cutter operator.
        """
        self._cutter_operators.delete(operator_id)