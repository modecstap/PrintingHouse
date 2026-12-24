"""Builds spiral binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.spiral_binder.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.spiral_binder.repository import SpiralBinderRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["SpiralBinderFactory"]


class SpiralBinderFactory:
    """Allocates ids and builds spiral_binders."""

    def __init__(self, store: SpiralBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, startup: Money) -> SpiralBinder:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param startup: the startup.

        :raises InvalidInput: when the stripped name is empty.

        :return: the SpiralBinder result.
        """
        name = stripped_required_name(name, "spiral_binder")
        return SpiralBinder(id=self._store.next_id(), name=name, startup=startup)

    @classmethod
    def rehydrate(cls, id: SpiralBinderID, name: str, startup: Money) -> SpiralBinder:  # pylint: disable=redefined-builtin
        """Rebuilds spiral binder from persisted fields without allocating an id.

        :param id: stored spiral binder id.
        :param name: stored name.
        :param startup: stored startup price.

        :return: spiral binder, marked corrupt when the stored name is blank.
        """
        binder = SpiralBinder(id=id, name=name, startup=startup)
        if not name.strip():
            binder.mark_corrupt()
        return binder