"""GlueOperator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.personal.glue_operator.factory import GlueOperatorFactory
from backend.new_core.personal.glue_operator.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.glue_operator.repository import GlueOperatorRepository
from backend.new_core.values import Money


__all__ = ["GlueOperatorCatalog"]


class GlueOperatorCatalog:
    """Loads and edits glue_operators."""

    def __init__(
        self,
        store: GlueOperatorRepository,
        factory: GlueOperatorFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def glue_operators(self) -> tuple[GlueOperator, ...]:
        """Returns every stored row.

        :return: the tuple[GlueOperator, ...] result.
        """
        return self._store.take_all()

    def glue_operator(self, entity_id: GlueOperatorID) -> GlueOperator:
        """Returns one row.

        :param entity_id: id of the row.

        :raises GlueOperatorNotFound: if there is no row.

        :return: the GlueOperator result.
        """
        return self._store.take(entity_id)

    def create_glue_operator(
        self,
        name: str, salary_by_operation: Money,
    ) -> GlueOperatorID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param salary_by_operation: the salary by operation.

        :return: the GlueOperatorID result.
        """
        entity = self._factory.new(name, salary_by_operation)
        self._store.save(entity)
        return entity.id

    def replace_glue_operator(
        self,
        entity_id: GlueOperatorID,
        name: str,
        salary_by_operation: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param salary_by_operation: new salary for one operation.

        :raises GlueOperatorNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, salary_by_operation)
        self._store.replace(entity)

    def delete_glue_operator(self, entity_id: GlueOperatorID) -> None:
        """Removes a row.

        :param entity_id:

        :raises GlueOperatorNotFound: if there is no row.
        :raises GlueOperatorInUse: if another row still references this glue operator.
        """
        self._store.delete(entity_id)
