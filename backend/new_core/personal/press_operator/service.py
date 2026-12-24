"""Press operator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.press_operator.factory import PressOperatorFactory
from backend.new_core.personal.press_operator.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.personal.press_operator.repository import PressOperatorRepository
from backend.new_core.values import Money


__all__ = ["PressOperatorCatalog"]


class PressOperatorCatalog:
    """Loads and edits press operators."""

    def __init__(
        self,
        press_operators: PressOperatorRepository,
        press_operator_factory: PressOperatorFactory,
    ) -> None:
        """Remembers the press operator store.

        :param press_operators: the press operators.
        :param press_operator_factory: the press operator factory.
        """
        self._press_operators = press_operators
        self._press_operator_factory = press_operator_factory

    def press_operators(self) -> tuple[PressOperator, ...]:
        """Returns every press operator.

        :return: the tuple[PressOperator, ...] result.
        """
        return self._press_operators.take_all()

    def press_operator(self, operator_id: PressOperatorID) -> PressOperator:
        """Returns one press operator.

        :param operator_id: id of the operator.

        :raises PressOperatorNotFound: if there is no operator.

        :return: the PressOperator result.
        """
        return self._press_operators.take(operator_id)

    def create_press_operator(
        self,
        name: str,
        salary_by_operation: Money,
    ) -> PressOperatorID:
        """Inserts a new press operator; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the PressOperatorID result.
        """
        operator = self._press_operator_factory.new(
            name, salary_by_operation)
        self._press_operators.save(operator)
        return operator.id

    def replace_press_operator(
        self,
        operator_id: PressOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param operator_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises PressOperatorNotFound: if there is no row with this id.
        """
        entity = self._press_operators.take(operator_id)
        entity.replace(name, salary_by_operation)
        self._press_operators.replace(entity)

    def delete_press_operator(self, operator_id: PressOperatorID) -> None:
        """Removes a press operator.

        :param operator_id:

        :raises PressOperatorNotFound: if there is no operator.
        :raises PressOperatorInUse: if another row still references this press operator.
        """
        self._press_operators.delete(operator_id)