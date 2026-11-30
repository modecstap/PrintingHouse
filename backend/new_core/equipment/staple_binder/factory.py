"""Builds staple binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.staple_binder.staple_binder import StapleBinder
from backend.new_core.equipment.staple_binder.repository import StapleBinderRepository
from backend.new_core.values.money import Money


__all__ = ["StapleBinderFactory"]


class StapleBinderFactory:
    """Allocates ids and builds staple_binders."""

    def __init__(self, store: StapleBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, startup: Money) -> StapleBinder:
        """Builds a row with a generated id.

        :param name: the name.
        :param startup: the startup.

        :return: the StapleBinder result.
        """
        return StapleBinder(
            id=self._store.next_id(),
            name=name,
            startup=startup,
        )
