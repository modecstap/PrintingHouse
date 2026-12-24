"""Builds staple binder catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.staple_binder.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder.repository import StapleBinderRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["StapleBinderFactory"]


class StapleBinderFactory:
    """Allocates ids and builds staple_binders."""

    def __init__(self, store: StapleBinderRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, startup: Money) -> StapleBinder:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param startup: the startup.

        :raises InvalidInput: when the stripped name is empty.

        :return: the StapleBinder result.
        """
        name = stripped_required_name(name, "staple_binder")
        return StapleBinder(id=self._store.next_id(), name=name, startup=startup)

    @classmethod
    def rehydrate(cls, id: StapleBinderID, name: str, startup: Money) -> StapleBinder:  # pylint: disable=redefined-builtin
        """Rebuilds staple binder from persisted fields without allocating an id.

        :param id: stored staple binder id.
        :param name: stored name.
        :param startup: stored startup price.

        :return: staple binder, marked corrupt when the stored name is blank.
        """
        binder = StapleBinder(id=id, name=name, startup=startup)
        if not name.strip():
            binder.mark_corrupt()
        return binder