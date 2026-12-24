"""GlueBinder entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.glue_binder.factory import GlueBinderFactory
from backend.new_core.equipment.glue_binder.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.glue_binder.repository import GlueBinderRepository
from backend.new_core.values import Money


__all__ = ["GlueBinderCatalog"]


class GlueBinderCatalog:
    """Loads and edits glue_binders."""

    def __init__(
        self,
        store: GlueBinderRepository,
        factory: GlueBinderFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def glue_binders(self) -> tuple[GlueBinder, ...]:
        """Returns every stored row.

        :return: the tuple[GlueBinder, ...] result.
        """
        return self._store.take_all()

    def glue_binder(self, entity_id: GlueBinderID) -> GlueBinder:
        """Returns one row.

        :param entity_id: id of the row.

        :raises GlueBinderNotFound: if there is no row.

        :return: the GlueBinder result.
        """
        return self._store.take(entity_id)

    def create_glue_binder(
        self,
        name: str, startup: Money,
    ) -> GlueBinderID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param startup: the startup.

        :return: the GlueBinderID result.
        """
        entity = self._factory.new(name, startup)
        self._store.save(entity)
        return entity.id

    def replace_glue_binder(
        self,
        entity_id: GlueBinderID,
        name: str,
        startup: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param startup: new startup price.

        :raises GlueBinderNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, startup)
        self._store.replace(entity)

    def delete_glue_binder(self, entity_id: GlueBinderID) -> None:
        """Removes a row.

        :param entity_id:

        :raises GlueBinderNotFound: if there is no row.
        :raises GlueBinderInUse: if another row still references this glue binder.
        """
        self._store.delete(entity_id)