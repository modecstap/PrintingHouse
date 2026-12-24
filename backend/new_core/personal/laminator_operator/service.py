"""Laminator operator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.laminator_operator.factory import (
    LaminatorOperatorFactory,
)
from backend.new_core.personal.laminator_operator.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator.repository import LaminatorOperatorRepository
from backend.new_core.values import Money


__all__ = ["LaminatorOperatorCatalog"]


class LaminatorOperatorCatalog:
    """Loads and edits laminator operators."""

    def __init__(
        self,
        laminator_operators: LaminatorOperatorRepository,
        laminator_operator_factory: LaminatorOperatorFactory,
    ) -> None:
        """Remembers the laminator operator store.

        :param laminator_operators: the laminator operators.
        :param laminator_operator_factory: the laminator operator factory.
        """
        self._laminator_operators = laminator_operators
        self._laminator_operator_factory = laminator_operator_factory

    def laminator_operators(self) -> tuple[LaminatorOperator, ...]:
        """Returns every laminator operator.

        :return: the tuple[LaminatorOperator, ...] result.
        """
        return self._laminator_operators.take_all()

    def laminator_operator(
        self,
        operator_id: LaminatorOperatorID,
    ) -> LaminatorOperator:
        """Returns one laminator operator.

        :param operator_id: id of the operator.

        :raises LaminatorOperatorNotFound: if there is no operator.

        :return: the LaminatorOperator result.
        """
        return self._laminator_operators.take(operator_id)

    def create_laminator_operator(
        self,
        name: str,
        salary_by_operation: Money,
    ) -> LaminatorOperatorID:
        """Inserts a new laminator operator; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the LaminatorOperatorID result.
        """
        operator = self._laminator_operator_factory.new(
            name, salary_by_operation)
        self._laminator_operators.save(operator)
        return operator.id

    def replace_laminator_operator(
        self,
        operator_id: LaminatorOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param operator_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises LaminatorOperatorNotFound: if there is no row with this id.
        """
        entity = self._laminator_operators.take(operator_id)
        entity.replace(name, salary_by_operation)
        self._laminator_operators.replace(entity)

    def delete_laminator_operator(
        self,
        operator_id: LaminatorOperatorID,
    ) -> None:
        """Removes a laminator operator.

        :param operator_id:

        :raises LaminatorOperatorNotFound: if there is no operator.
        :raises LaminatorOperatorInUse: if another row still references this laminator operator.
        """
        self._laminator_operators.delete(operator_id)