"""StapleBinder entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.staple_binder.factory import StapleBinderFactory
from backend.new_core.equipment.staple_binder.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder.repository import StapleBinderRepository
from backend.new_core.values import Money


__all__ = ["StapleBinderCatalog"]


class StapleBinderCatalog:
    """Loads and edits staple_binders."""

    def __init__(
        self,
        store: StapleBinderRepository,
        factory: StapleBinderFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def staple_binders(self) -> tuple[StapleBinder, ...]:
        """Returns every stored row.

        :return: the tuple[StapleBinder, ...] result.
        """
        return self._store.take_all()

    def staple_binder(self, entity_id: StapleBinderID) -> StapleBinder:
        """Returns one row.

        :param entity_id: id of the row.

        :raises StapleBinderNotFound: if there is no row.

        :return: the StapleBinder result.
        """
        return self._store.take(entity_id)

    def create_staple_binder(
        self,
        name: str, startup: Money,
    ) -> StapleBinderID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param startup: the startup.

        :return: the StapleBinderID result.
        """
        entity = self._factory.new(name, startup)
        self._store.save(entity)
        return entity.id

    def replace_staple_binder(
        self,
        entity_id: StapleBinderID,
        name: str,
        startup: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param startup: new startup price.

        :raises StapleBinderNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, startup)
        self._store.replace(entity)

    def delete_staple_binder(self, entity_id: StapleBinderID) -> None:
        """Removes a row.

        :param entity_id:

        :raises StapleBinderNotFound: if there is no row.
        :raises StapleBinderInUse: if another row still references this staple binder.
        """
        self._store.delete(entity_id)