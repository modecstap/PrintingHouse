"""Builds staple catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.materials.staple.staple import Staple, StapleID
from backend.new_core.materials.staple.repository import StapleRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["StapleFactory"]


class StapleFactory:
    """Allocates ids and builds staples."""

    def __init__(self, store: StapleRepository) -> None:
        """Initializes this instance.

        :param store: the catalog store.
        """
        self._store = store

    def new(self, name: str, price: Money) -> Staple:
        """Builds a row with a generated id and validated name.

        :param name: the name.
        :param price: the price.

        :raises InvalidInput: when the stripped name is empty.

        :return: the Staple result.
        """
        name = stripped_required_name(name, "staple")
        return Staple(id=self._store.next_id(), name=name, price=price)

    @classmethod
    def rehydrate(cls, id: StapleID, name: str, price: Money) -> Staple:  # pylint: disable=redefined-builtin
        """Rebuilds staple from persisted fields without allocating an id.

        :param id: stored staple id.
        :param name: stored name.
        :param price: stored price.

        :return: staple, marked corrupt when the stored name is blank.
        """
        staple = Staple(id=id, name=name, price=price)
        if not name.strip():
            staple.mark_corrupt()
        return staple