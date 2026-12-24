"""Die-cut operator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.die_cutter_operator.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator.factory import (
    DieCutterOperatorFactory,
)
from backend.new_core.personal.die_cutter_operator.repository import (
    DieCutterOperatorRepository,
)
from backend.new_core.values import Money


__all__ = ["DieCutterOperatorCatalog"]


class DieCutterOperatorCatalog:
    """Loads and edits die-cut operators."""

    def __init__(
        self,
        die_cut_operators: DieCutterOperatorRepository,
        die_cut_operator_factory: DieCutterOperatorFactory,
    ) -> None:
        """Remembers the die-cut operator store.

        :param die_cut_operators: the die cut operators.
        :param die_cut_operator_factory: the die cut operator factory.
        """
        self._die_cut_operators = die_cut_operators
        self._die_cut_operator_factory = die_cut_operator_factory

    def die_cut_operators(self) -> tuple[DieCutterOperator, ...]:
        """Returns every die-cut operator.

        :return: the tuple[DieCutterOperator, ...] result.
        """
        return self._die_cut_operators.take_all()

    def die_cut_operator(
        self,
        operator_id: DieCutterOperatorID,
    ) -> DieCutterOperator:
        """Returns one die-cut operator.

        :param operator_id: id of the operator.

        :raises DieCutterOperatorNotFound: if there is no operator.

        :return: the DieCutterOperator result.
        """
        return self._die_cut_operators.take(operator_id)

    def create_die_cut_operator(
        self,
        name: str,
        salary_by_operation: Money,
    ) -> DieCutterOperatorID:
        """Inserts a new die-cut operator; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the DieCutterOperatorID result.
        """
        operator = self._die_cut_operator_factory.new(
            name, salary_by_operation)
        self._die_cut_operators.save(operator)
        return operator.id

    def replace_die_cut_operator(
        self,
        operator_id: DieCutterOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param operator_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises DieCutterOperatorNotFound: if there is no row with this id.
        """
        entity = self._die_cut_operators.take(operator_id)
        entity.replace(name, salary_by_operation)
        self._die_cut_operators.replace(entity)

    def delete_die_cut_operator(
        self,
        operator_id: DieCutterOperatorID,
    ) -> None:
        """Removes a die-cut operator.

        :param operator_id:

        :raises DieCutterOperatorNotFound: if there is no operator.
        :raises DieCutterOperatorInUse: if another row still references this die-cut operator.
        """
        self._die_cut_operators.delete(operator_id)