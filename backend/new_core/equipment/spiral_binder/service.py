"""SpiralBinder entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.spiral_binder.factory import SpiralBinderFactory
from backend.new_core.equipment.spiral_binder.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.spiral_binder.repository import SpiralBinderRepository
from backend.new_core.values import Money


__all__ = ["SpiralBinderCatalog"]


class SpiralBinderCatalog:
    """Loads and edits spiral_binders."""

    def __init__(
        self,
        store: SpiralBinderRepository,
        factory: SpiralBinderFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def spiral_binders(self) -> tuple[SpiralBinder, ...]:
        """Returns every stored row.

        :return: the tuple[SpiralBinder, ...] result.
        """
        return self._store.take_all()

    def spiral_binder(self, entity_id: SpiralBinderID) -> SpiralBinder:
        """Returns one row.

        :param entity_id: id of the row.

        :raises SpiralBinderNotFound: if there is no row.

        :return: the SpiralBinder result.
        """
        return self._store.take(entity_id)

    def create_spiral_binder(
        self,
        name: str, startup: Money,
    ) -> SpiralBinderID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param startup: the startup.

        :return: the SpiralBinderID result.
        """
        entity = self._factory.new(name, startup)
        self._store.save(entity)
        return entity.id

    def replace_spiral_binder(
        self,
        entity_id: SpiralBinderID,
        name: str,
        startup: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param startup: new startup price.

        :raises SpiralBinderNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, startup)
        self._store.replace(entity)

    def delete_spiral_binder(self, entity_id: SpiralBinderID) -> None:
        """Removes a row.

        :param entity_id:

        :raises SpiralBinderNotFound: if there is no row.
        :raises SpiralBinderInUse: if another row still references this spiral binder.
        """
        self._store.delete(entity_id)