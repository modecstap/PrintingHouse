"""Staple entity catalog use cases."""

from __future__ import annotations

from backend.new_core.materials.staple.factory import StapleFactory
from backend.new_core.materials.staple.staple import Staple, StapleID
from backend.new_core.materials.staple.repository import StapleRepository
from backend.new_core.values import Money


__all__ = ["StapleCatalog"]


class StapleCatalog:
    """Loads and edits staples."""

    def __init__(
        self,
        store: StapleRepository,
        factory: StapleFactory,
    ) -> None:
        """Remembers the catalog store.

        :param store: the store.
        :param factory: the factory.
        """
        self._store = store
        self._factory = factory

    def staples(self) -> tuple[Staple, ...]:
        """Returns every stored row.

        :return: the tuple[Staple, ...] result.
        """
        return self._store.take_all()

    def staple(self, entity_id: StapleID) -> Staple:
        """Returns one row.

        :param entity_id: id of the row.

        :raises StapleNotFound: if there is no row.

        :return: the Staple result.
        """
        return self._store.take(entity_id)

    def create_staple(
        self,
        name: str, price: Money,
    ) -> StapleID:
        """Inserts a new row; the store assigns the id.

        :param name: the name.
        :param price: the price.

        :return: the StapleID result.
        """
        entity = self._factory.new(name, price)
        self._store.save(entity)
        return entity.id

    def replace_staple(
        self,
        entity_id: StapleID,
        name: str,
        price: Money,
    ) -> None:
        """Overwrites non-id fields of an existing row after take.

        :param entity_id: id of the row to update.
        :param name: new name.
        :param price: new price.

        :raises StapleNotFound: if there is no row with this id.
        """
        entity = self._store.take(entity_id)
        entity.replace(name, price)
        self._store.replace(entity)

    def delete_staple(self, entity_id: StapleID) -> None:
        """Removes a row.

        :param entity_id:

        :raises StapleNotFound: if there is no row.
        :raises StapleInUse: if another row still references this staple.
        """
        self._store.delete(entity_id)
