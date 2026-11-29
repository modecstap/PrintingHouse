"""Builds cutter-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.cutter_operator.cutter_operator import CutterOperator
from backend.new_core.personal.cutter_operator.repository import (
    CutterOperatorRepository,
)
from backend.new_core.values.money import Money


__all__ = ["CutterOperatorFactory"]


class CutterOperatorFactory:
    """Allocates cutter-operator ids and builds rows."""

    def __init__(self, cutter_operators: CutterOperatorRepository) -> None:
        """Initializes this instance.

        :param cutter_operators: the cutter operators.
        """
        self._cutter_operators = cutter_operators

    def create(self, name: str, salary_by_operation: Money) -> CutterOperator:
        """Builds a cutter operator with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the CutterOperator result.
        """
        return CutterOperator(
            id=self._cutter_operators.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )