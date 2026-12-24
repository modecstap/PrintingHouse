"""Builds staple-operator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.personal.staple_operator.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.staple_operator.repository import StapleOperatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["StapleOperatorFactory"]


class StapleOperatorFactory:
    """Allocates ids and builds operators."""

    def __init__(self, store: StapleOperatorRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, salary_by_operation: Money) -> StapleOperator:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :raises InvalidInput: when the stripped name is empty.

        :return: the StapleOperator result.
        """
        name = stripped_required_name(name, "staple_operator")
        return StapleOperator(id=self._store.next_id(), name=name, salary_by_operation=salary_by_operation)

    @classmethod
    def rehydrate(cls, id: StapleOperatorID, name: str, salary_by_operation: Money) -> StapleOperator:  # pylint: disable=redefined-builtin
        """Rebuilds operator from persisted fields without allocating an id.

        :param id: stored operator id.
        :param name: stored name.
        :param salary_by_operation: stored salary.

        :return: operator, marked corrupt when the stored name is blank.
        """
        operator = StapleOperator(id=id, name=name, salary_by_operation=salary_by_operation)
        if not name.strip():
            operator.mark_corrupt()
        return operator
