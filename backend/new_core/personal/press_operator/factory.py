"""Builds press-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.press_operator.press_operator import PressOperator, PressOperatorID
from backend.new_core.personal.press_operator.repository import PressOperatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["PressOperatorFactory"]


class PressOperatorFactory:
    """Allocates ids and builds operators."""

    def __init__(self, press_operators: PressOperatorRepository) -> None:
        """Initializes this instance.

        :param press_operators: the catalog store.
        """
        self._press_operators = press_operators

    def new(self, name: str, salary_by_operation: Money) -> PressOperator:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :raises InvalidInput: when the stripped name is empty.

        :return: the PressOperator result.
        """
        name = stripped_required_name(name, "press operator")
        return PressOperator(id=self._press_operators.next_id(), name=name, salary_by_operation=salary_by_operation)

    @classmethod
    def rehydrate(cls, id: PressOperatorID, name: str, salary_by_operation: Money) -> PressOperator:  # pylint: disable=redefined-builtin
        """Rebuilds operator from persisted fields without allocating an id.

        :param id: stored operator id.
        :param name: stored name.
        :param salary_by_operation: stored salary.

        :return: operator, marked corrupt when the stored name is blank.
        """
        operator = PressOperator(id=id, name=name, salary_by_operation=salary_by_operation)
        if not name.strip():
            operator.mark_corrupt()
        return operator
