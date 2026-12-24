"""Builds laminator catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.equipment.laminator.laminator import Laminator, LaminatorID
from backend.new_core.materials.film import LaminateKind
from backend.new_core.equipment.laminator.repository import LaminatorRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["LaminatorFactory"]


class LaminatorFactory:
    """Allocates laminator ids and builds laminators."""

    def __init__(self, laminators: LaminatorRepository) -> None:
        """Initializes this instance.

        :param laminators: the laminators.
        """
        self._laminators = laminators

    def new(
        self,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> Laminator:
        """Builds a laminator with a generated id and validated name.

        :param name: the name.
        :param startup: the startup.
        :param kind: roll or packet.

        :raises InvalidInput: when the stripped name is empty.

        :return: the Laminator result.
        """
        name = stripped_required_name(name, "laminator")
        return Laminator(
            id=self._laminators.next_id(),
            name=name,
            startup=startup,
            kind=kind,
        )

    @classmethod
    def rehydrate(  # pylint: disable=redefined-builtin
        cls,
        id: LaminatorID,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> Laminator:
        """Rebuilds a laminator from persisted fields without allocating an id.

        :param id: stored laminator id.
        :param name: stored name.
        :param startup: stored startup price.
        :param kind: stored roll or packet kind.

        :return: laminator, marked corrupt when the stored name is blank.
        """
        laminator = Laminator(id=id, name=name, startup=startup, kind=kind)
        if not name.strip():
            laminator.mark_corrupt()
        return laminator