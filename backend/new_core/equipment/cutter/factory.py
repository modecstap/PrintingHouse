"""Builds cutter catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.cutter.cutter import Cutter
from backend.new_core.equipment.cutter.repository import CutterRepository


__all__ = ["CutterFactory"]


class CutterFactory:
    """Allocates cutter ids and builds cutters."""

    def __init__(self, cutters: CutterRepository) -> None:
        """Initializes this instance.

        :param cutters: the cutters.
        """
        self._cutters = cutters

    def create(self, name: str, max_stack: int) -> Cutter:
        """Builds a cutter with a generated id.

        :param name: the name.
        :param max_stack: the max stack.

        :return: the Cutter result.
        """
        return Cutter(
            id=self._cutters.next_id(),
            name=name,
            max_stack=max_stack,
        )