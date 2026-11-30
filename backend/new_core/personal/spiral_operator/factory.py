"""Builds spiral operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.spiral_operator.spiral_operator import SpiralOperator
from backend.new_core.personal.spiral_operator.repository import SpiralOperatorRepository
from backend.new_core.values.money import Money


__all__ = ["SpiralOperatorFactory"]


class SpiralOperatorFactory:
    """Allocates ids and builds spiral_operators."""

    def __init__(self, store: SpiralOperatorRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, salary_by_operation: Money) -> SpiralOperator:
        """Builds a row with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the SpiralOperator result.
        """
        return SpiralOperator(
            id=self._store.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )
