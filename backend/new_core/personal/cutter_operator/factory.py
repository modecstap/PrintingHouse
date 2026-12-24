"""Builds cutter-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.cutter_operator.cutter_operator import CutterOperator, CutterOperatorID
from backend.new_core.personal.cutter_operator.repository import CutterOperatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["CutterOperatorFactory"]


class CutterOperatorFactory:
    """Allocates ids and builds operators."""

    def __init__(self, cutter_operators: CutterOperatorRepository) -> None:
        """Initializes this instance.

        :param cutter_operators: the catalog store.
        """
        self._cutter_operators = cutter_operators

    def new(self, name: str, salary_by_operation: Money) -> CutterOperator:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :raises InvalidInput: when the stripped name is empty.

        :return: the CutterOperator result.
        """
        name = stripped_required_name(name, "cutter operator")
        return CutterOperator(id=self._cutter_operators.next_id(), name=name, salary_by_operation=salary_by_operation)

    @classmethod
    def rehydrate(cls, id: CutterOperatorID, name: str, salary_by_operation: Money) -> CutterOperator:  # pylint: disable=redefined-builtin
        """Rebuilds operator from persisted fields without allocating an id.

        :param id: stored operator id.
        :param name: stored name.
        :param salary_by_operation: stored salary.

        :return: operator, marked corrupt when the stored name is blank.
        """
        operator = CutterOperator(id=id, name=name, salary_by_operation=salary_by_operation)
        if not name.strip():
            operator.mark_corrupt()
        return operator
