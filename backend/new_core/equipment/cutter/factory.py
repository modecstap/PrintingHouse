"""Builds cutter catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.cutter.cutter import (
    Cutter,
    CutterID,
    _require_positive_max_stack,
)
from backend.new_core.equipment.cutter.repository import CutterRepository
from backend.new_core.name import stripped_required_name


__all__ = ["CutterFactory"]


class CutterFactory:
    """Allocates cutter ids and builds cutters."""

    def __init__(self, cutters: CutterRepository) -> None:
        """Initializes this instance.

        :param cutters: the cutters.
        """
        self._cutters = cutters

    def new(self, name: str, max_stack: int) -> Cutter:
        """Builds a cutter with a generated id and validated fields.

        :param name: the name.
        :param max_stack: the max stack.

        :raises InvalidInput: when the stripped name is empty or max_stack
        is not positive.

        :return: the Cutter result.
        """
        name = stripped_required_name(name, "cutter")
        _require_positive_max_stack(max_stack)
        return Cutter(id=self._cutters.next_id(), name=name, max_stack=max_stack)

    @classmethod
    def rehydrate(  # pylint: disable=redefined-builtin
        cls,
        id: CutterID,
        name: str,
        max_stack: int,
    ) -> Cutter:
        """Rebuilds a cutter from persisted fields without allocating an id.

        :param id: stored cutter id.
        :param name: stored name.
        :param max_stack: stored maximum stack height.

        :return: cutter, marked corrupt when the stored name is blank or
        max_stack is not positive.
        """
        cutter = Cutter(id=id, name=name, max_stack=max_stack)
        if not name.strip() or max_stack <= 0:
            cutter.mark_corrupt()
        return cutter