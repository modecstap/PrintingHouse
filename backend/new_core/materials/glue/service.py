"""Glue entity catalog use cases."""

from __future__ import annotations

from backend.new_core.materials.glue.factory import GlueFactory
from backend.new_core.materials.glue.glue import Glue, GlueID
from backend.new_core.materials.glue.repository import GlueRepository
from backend.new_core.values import Money


__all__ = ["GlueCatalog"]


class GlueCatalog:
    """Loads and edits glues."""

    def __init__(
        self,
        store: GlueRepository,
        factory: GlueFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def glues(self) -> tuple[Glue, ...]:
        """Returns every stored row.

        :return: the tuple[Glue, ...] result.
        """
        return self._store.take_all()

    def glue(self, entity_id: GlueID) -> Glue:
        """Returns one row.

        :param entity_id: id of the row.

        :raises GlueNotFound: if there is no row.

        :return: the Glue result.
        """
        return self._store.take(entity_id)

    def create_glue(
        self,
        name: str, price: Money,
    ) -> GlueID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param price: the price.

        :return: the GlueID result.
        """
        entity = self._factory.new(name, price)
        self._store.save(entity)
        return entity.id

    def replace_glue(
        self,
        entity_id: GlueID,
        name: str,
        price: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param price: new price.

        :raises GlueNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, price)
        self._store.replace(entity)

    def delete_glue(self, entity_id: GlueID) -> None:
        """Removes a row.

        :param entity_id:

        :raises GlueNotFound: if there is no row.
        :raises GlueInUse: if another row still references this glue.
        """
        self._store.delete(entity_id)
