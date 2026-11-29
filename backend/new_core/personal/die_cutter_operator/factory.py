"""Builds die-cut-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.die_cutter_operator.die_cutter_operator import (
    DieCutterOperator,
)
from backend.new_core.personal.die_cutter_operator.repository import (
    DieCutterOperatorRepository,
)
from backend.new_core.values.money import Money


__all__ = ["DieCutterOperatorFactory"]


class DieCutterOperatorFactory:
    """Allocates die-cut-operator ids and builds rows."""

    def __init__(self, die_cut_operators: DieCutterOperatorRepository) -> None:
        """Initializes this instance.

        :param die_cut_operators: the die cut operators.
        """
        self._die_cut_operators = die_cut_operators

    def create(
            self,
            name: str,
            salary_by_operation: Money) -> DieCutterOperator:
        """Builds a die-cut operator with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the DieCutterOperator result.
        """
        return DieCutterOperator(
            id=self._die_cut_operators.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )