"""Builds spiral binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.spiral_binder.spiral_binder import SpiralBinder
from backend.new_core.equipment.spiral_binder.repository import SpiralBinderRepository
from backend.new_core.values.money import Money


__all__ = ["SpiralBinderFactory"]


class SpiralBinderFactory:
    """Allocates ids and builds spiral_binders."""

    def __init__(self, store: SpiralBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, startup: Money) -> SpiralBinder:
        """Builds a row with a generated id.

        :param name: the name.
        :param startup: the startup.

        :return: the SpiralBinder result.
        """
        return SpiralBinder(
            id=self._store.next_id(),
            name=name,
            startup=startup,
        )
