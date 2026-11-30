"""Builds staple catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.materials.staple.staple import Staple
from backend.new_core.materials.staple.repository import StapleRepository
from backend.new_core.values.money import Money


__all__ = ["StapleFactory"]


class StapleFactory:
    """Allocates ids and builds staples."""

    def __init__(self, store: StapleRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def create(self, name: str, price: Money) -> Staple:
        """Builds a row with a generated id.

        :param name: the name.
        :param price: the price.

        :return: the Staple result.
        """
        return Staple(
            id=self._store.next_id(),
            name=name,
            price=price,
        )
