"""Builds staple operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.staple_operator.staple_operator import StapleOperator
from backend.new_core.personal.staple_operator.repository import StapleOperatorRepository
from backend.new_core.values.money import Money


__all__ = ["StapleOperatorFactory"]


class StapleOperatorFactory:
    """Allocates ids and builds staple_operators."""

    def __init__(self, store: StapleOperatorRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, salary_by_operation: Money) -> StapleOperator:
        """Builds a row with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the StapleOperator result.
        """
        return StapleOperator(
            id=self._store.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )
