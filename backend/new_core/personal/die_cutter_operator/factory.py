"""Builds die-cutter-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.die_cutter_operator.die_cutter_operator import DieCutterOperator, DieCutterOperatorID
from backend.new_core.personal.die_cutter_operator.repository import DieCutterOperatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["DieCutterOperatorFactory"]


class DieCutterOperatorFactory:
    """Allocates ids and builds operators."""

    def __init__(self, die_cut_operators: DieCutterOperatorRepository) -> None:
        """Initializes this instance.

        :param die_cut_operators: the catalog store.
        """
        self._die_cut_operators = die_cut_operators

    def new(self, name: str, salary_by_operation: Money) -> DieCutterOperator:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :raises InvalidInput: when the stripped name is empty.

        :return: the DieCutterOperator result.
        """
        name = stripped_required_name(name, "die cutter operator")
        return DieCutterOperator(id=self._die_cut_operators.next_id(), name=name, salary_by_operation=salary_by_operation)

    @classmethod
    def rehydrate(cls, id: DieCutterOperatorID, name: str, salary_by_operation: Money) -> DieCutterOperator:  # pylint: disable=redefined-builtin
        """Rebuilds operator from persisted fields without allocating an id.

        :param id: stored operator id.
        :param name: stored name.
        :param salary_by_operation: stored salary.

        :return: operator, marked corrupt when the stored name is blank.
        """
        operator = DieCutterOperator(id=id, name=name, salary_by_operation=salary_by_operation)
        if not name.strip():
            operator.mark_corrupt()
        return operator
