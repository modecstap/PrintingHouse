"""Builds glue operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.glue_operator.glue_operator import GlueOperator
from backend.new_core.personal.glue_operator.repository import GlueOperatorRepository
from backend.new_core.values.money import Money


__all__ = ["GlueOperatorFactory"]


class GlueOperatorFactory:
    """Allocates ids and builds glue_operators."""

    def __init__(self, store: GlueOperatorRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, salary_by_operation: Money) -> GlueOperator:
        """Builds a row with a generated id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the GlueOperator result.
        """
        return GlueOperator(
            id=self._store.next_id(),
            name=name,
            salary_by_operation=salary_by_operation,
        )
