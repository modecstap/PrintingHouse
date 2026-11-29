"""Builds press-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.press_operator.press_operator import PressOperator
from backend.new_core.personal.press_operator.repository import PressOperatorRepository
from backend.new_core.values.money import Money


__all__ = ["PressOperatorFactory"]


class PressOperatorFactory:
    """Allocates press-operator ids and builds rows."""

    def __init__(self, press_operators: PressOperatorRepository) -> None:
        """Initializes this instance.

        :param press_operators: the press operators.
        """
        self._press_operators = press_operators

    def create(self, name: str, salary_by_operation: Money) -> PressOperator:
        """Builds a press operator with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the PressOperator result.
        """
        return PressOperator(
            id=self._press_operators.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )