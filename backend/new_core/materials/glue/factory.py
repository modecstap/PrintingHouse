"""Builds glue catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.materials.glue.glue import Glue
from backend.new_core.materials.glue.repository import GlueRepository
from backend.new_core.values.money import Money


__all__ = ["GlueFactory"]


class GlueFactory:
    """Allocates ids and builds glues."""

    def __init__(self, store: GlueRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, price: Money) -> Glue:
        """Builds a row with a generated id.

        :param name: the name.
        :param price: the price.

        :return: the Glue result.
        """
        return Glue(
            id=self._store.next_id(),
            name=name,
            price=price,
        )
