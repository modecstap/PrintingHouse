"""Builds laminator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.laminator.laminator import Laminator
from backend.new_core.equipment.laminator.repository import LaminatorRepository
from backend.new_core.values.money import Money


__all__ = ["LaminatorFactory"]


class LaminatorFactory:
    """Allocates laminator ids and builds laminators."""

    def __init__(self, laminators: LaminatorRepository) -> None:
        """Initializes this instance.

        :param laminators: the laminators.
        """
        self._laminators = laminators

    def create(self, name: str, startup: Money) -> Laminator:
        """Builds a laminator with a generated id.

        :param name: the name.
        :param startup: the startup.

        :return: the Laminator result.
        """
        return Laminator(
            id=self._laminators.next_id(),
            name=name,
            startup=startup,
        )