"""Builds glue binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.glue_binder.glue_binder import GlueBinder
from backend.new_core.equipment.glue_binder.repository import GlueBinderRepository
from backend.new_core.values.money import Money


__all__ = ["GlueBinderFactory"]


class GlueBinderFactory:
    """Allocates ids and builds glue_binders."""

    def __init__(self, store: GlueBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, startup: Money) -> GlueBinder:
        """Builds a row with a generated id.

        :param name: the name.
        :param startup: the startup.

        :return: the GlueBinder result.
        """
        return GlueBinder(
            id=self._store.next_id(),
            name=name,
            startup=startup,
        )
