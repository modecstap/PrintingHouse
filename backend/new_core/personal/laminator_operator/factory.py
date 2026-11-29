"""Builds laminator-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.laminator_operator.laminator_operator import (
    LaminatorOperator,
)
from backend.new_core.personal.laminator_operator.repository import (
    LaminatorOperatorRepository,
)
from backend.new_core.values.money import Money


__all__ = ["LaminatorOperatorFactory"]


class LaminatorOperatorFactory:
    """Allocates laminator-operator ids and builds rows."""

    def __init__(
            self,
            laminator_operators: LaminatorOperatorRepository) -> None:
        """Initializes this instance.

        :param laminator_operators: the laminator operators.
        """
        self._laminator_operators = laminator_operators

    def create(
            self,
            name: str,
            salary_by_operation: Money) -> LaminatorOperator:
        """Builds a laminator operator with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the LaminatorOperator result.
        """
        return LaminatorOperator(
            id=self._laminator_operators.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )