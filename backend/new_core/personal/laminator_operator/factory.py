"""Builds laminator-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.laminator_operator.laminator_operator import LaminatorOperator, LaminatorOperatorID
from backend.new_core.personal.laminator_operator.repository import LaminatorOperatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["LaminatorOperatorFactory"]


class LaminatorOperatorFactory:
    """Allocates ids and builds operators."""

    def __init__(self, laminator_operators: LaminatorOperatorRepository) -> None:
        """Initializes this instance.

        :param laminator_operators: the catalog store.
        """
        self._laminator_operators = laminator_operators

    def new(self, name: str, salary_by_operation: Money) -> LaminatorOperator:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :raises InvalidInput: when the stripped name is empty.

        :return: the LaminatorOperator result.
        """
        name = stripped_required_name(name, "laminator operator")
        return LaminatorOperator(id=self._laminator_operators.next_id(), name=name, salary_by_operation=salary_by_operation)

    @classmethod
    def rehydrate(cls, id: LaminatorOperatorID, name: str, salary_by_operation: Money) -> LaminatorOperator:  # pylint: disable=redefined-builtin
        """Rebuilds operator from persisted fields without allocating an id.

        :param id: stored operator id.
        :param name: stored name.
        :param salary_by_operation: stored salary.

        :return: operator, marked corrupt when the stored name is blank.
        """
        operator = LaminatorOperator(id=id, name=name, salary_by_operation=salary_by_operation)
        if not name.strip():
            operator.mark_corrupt()
        return operator
