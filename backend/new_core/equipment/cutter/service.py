"""Cutter entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.cutter.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter.factory import CutterFactory
from backend.new_core.equipment.cutter.repository import CutterRepository


__all__ = ["CutterCatalog"]


class CutterCatalog:
    """Loads and edits cutters."""

    def __init__(
        self,
        cutters: CutterRepository,
        cutter_factory: CutterFactory,
    ) -> None:
        """Remembers the cutter store.

        :param cutters: the cutters.
        :param cutter_factory: the cutter factory.
        """
        self._cutters = cutters
        self._cutter_factory = cutter_factory

    def cutters(self) -> tuple[Cutter, ...]:
        """Returns every stored cutter.

        :return: the tuple[Cutter, ...] result.
        """
        return self._cutters.take_all()

    def cutter(self, cutter_id: CutterID) -> Cutter:
        """Returns one cutter.

        :param cutter_id: id of the cutter.

        :raises CutterNotFound: if there is no cutter.

        :return: the Cutter result.
        """
        return self._cutters.take(cutter_id)

    def create_cutter(self, name: str, max_stack: int) -> CutterID:
        """Inserts a new cutter; the store assigns the id.

        :param name: the name.
        :param max_stack: the max stack.

        :return: the CutterID result.
        """
        cutter = self._cutter_factory.new(name, max_stack)
        self._cutters.save(cutter)
        return cutter.id

    def replace_cutter(self, cutter_id: CutterID, name: str, max_stack: int) -> None:
        """Overwrites non-id fields of an existing cutter after take.

        :param cutter_id: id of the cutter to update.
        :param name: new display name.
        :param max_stack: new maximum stack height.

        :raises CutterNotFound: if there is no cutter with this id.
        """
        entity = self._cutters.take(cutter_id)
        entity.replace(name, max_stack)
        self._cutters.replace(entity)

    def delete_cutter(self, cutter_id: CutterID) -> None:
        """Removes a cutter.

        :param cutter_id:

        :raises CutterNotFound: if there is no cutter.
        :raises CutterInUse: if another row still references this cutter.
        """
        self._cutters.delete(cutter_id)