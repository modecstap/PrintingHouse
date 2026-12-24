"""SpiralOperator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.spiral_operator.factory import SpiralOperatorFactory
from backend.new_core.personal.spiral_operator.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.spiral_operator.repository import SpiralOperatorRepository
from backend.new_core.values import Money


__all__ = ["SpiralOperatorCatalog"]


class SpiralOperatorCatalog:
    """Loads and edits spiral_operators."""

    def __init__(
        self,
        store: SpiralOperatorRepository,
        factory: SpiralOperatorFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def spiral_operators(self) -> tuple[SpiralOperator, ...]:
        """Returns every stored row.

        :return: the tuple[SpiralOperator, ...] result.
        """
        return self._store.take_all()

    def spiral_operator(self, entity_id: SpiralOperatorID) -> SpiralOperator:
        """Returns one row.

        :param entity_id: id of the row.

        :raises SpiralOperatorNotFound: if there is no row.

        :return: the SpiralOperator result.
        """
        return self._store.take(entity_id)

    def create_spiral_operator(
        self,
        name: str, salary_by_operation: Money,
    ) -> SpiralOperatorID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the SpiralOperatorID result.
        """
        entity = self._factory.new(name, salary_by_operation)
        self._store.save(entity)
        return entity.id

    def replace_spiral_operator(
        self,
        entity_id: SpiralOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises SpiralOperatorNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, salary_by_operation)
        self._store.replace(entity)

    def delete_spiral_operator(self, entity_id: SpiralOperatorID) -> None:
        """Removes a row.

        :param entity_id:

        :raises SpiralOperatorNotFound: if there is no row.
        :raises SpiralOperatorInUse: if another row still references this spiral operator.
        """
        self._store.delete(entity_id)
