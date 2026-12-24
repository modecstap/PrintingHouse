"""Builds glue catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.materials.glue.glue import Glue, GlueID
from backend.new_core.materials.glue.repository import GlueRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["GlueFactory"]


class GlueFactory:
    """Allocates ids and builds glues."""

    def __init__(self, store: GlueRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, price: Money) -> Glue:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param price: the price.

        :raises InvalidInput: when the stripped name is empty.

        :return: the Glue result.
        """
        name = stripped_required_name(name, "glue")
        return Glue(id=self._store.next_id(), name=name, price=price)

    @classmethod
    def rehydrate(cls, id: GlueID, name: str, price: Money) -> Glue:  # pylint: disable=redefined-builtin
        """Rebuilds glue from persisted fields without allocating an id.

        :param id: stored glue id.
        :param name: stored name.
        :param price: stored price.

        :return: glue, marked corrupt when the stored name is blank.
        """
        glue = Glue(id=id, name=name, price=price)
        if not name.strip():
            glue.mark_corrupt()
        return glue