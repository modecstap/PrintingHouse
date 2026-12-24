"""Builds glue binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.glue_binder.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.glue_binder.repository import GlueBinderRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["GlueBinderFactory"]


class GlueBinderFactory:
    """Allocates ids and builds glue_binders."""

    def __init__(self, store: GlueBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, startup: Money) -> GlueBinder:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param startup: the startup.

        :raises InvalidInput: when the stripped name is empty.

        :return: the GlueBinder result.
        """
        name = stripped_required_name(name, "glue_binder")
        return GlueBinder(id=self._store.next_id(), name=name, startup=startup)

    @classmethod
    def rehydrate(cls, id: GlueBinderID, name: str, startup: Money) -> GlueBinder:  # pylint: disable=redefined-builtin
        """Rebuilds glue binder from persisted fields without allocating an id.

        :param id: stored glue binder id.
        :param name: stored name.
        :param startup: stored startup price.

        :return: glue binder, marked corrupt when the stored name is blank.
        """
        binder = GlueBinder(id=id, name=name, startup=startup)
        if not name.strip():
            binder.mark_corrupt()
        return binder