"""StapleOperator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.staple_operator.factory import StapleOperatorFactory
from backend.new_core.personal.staple_operator.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.staple_operator.repository import StapleOperatorRepository
from backend.new_core.values import Money


__all__ = ["StapleOperatorCatalog"]


class StapleOperatorCatalog:
    """Loads and edits staple_operators."""

    def __init__(
        self,
        store: StapleOperatorRepository,
        factory: StapleOperatorFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def staple_operators(self) -> tuple[StapleOperator, ...]:
        """Returns every stored row.

        :return: the tuple[StapleOperator, ...] result.
        """
        return self._store.take_all()

    def staple_operator(self, entity_id: StapleOperatorID) -> StapleOperator:
        """Returns one row.

        :param entity_id: id of the row.

        :raises StapleOperatorNotFound: if there is no row.

        :return: the StapleOperator result.
        """
        return self._store.take(entity_id)

    def create_staple_operator(
        self,
        name: str, salary_by_operation: Money,
    ) -> StapleOperatorID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the StapleOperatorID result.
        """
        entity = self._factory.new(name, salary_by_operation)
        self._store.save(entity)
        return entity.id

    def replace_staple_operator(
        self,
        entity_id: StapleOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises StapleOperatorNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, salary_by_operation)
        self._store.replace(entity)

    def delete_staple_operator(self, entity_id: StapleOperatorID) -> None:
        """Removes a row.

        :param entity_id:

        :raises StapleOperatorNotFound: if there is no row.
        :raises StapleOperatorInUse: if another row still references this staple operator.
        """
        self._store.delete(entity_id)
