"""Laminator entity catalog use cases."""

from __future__ import annotations

from backend.new_core.equipment.laminator.factory import LaminatorFactory
from backend.new_core.equipment.laminator.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator.repository import LaminatorRepository
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values import Money


__all__ = ["LaminatorCatalog"]


class LaminatorCatalog:
    """Loads and edits laminators."""

    def __init__(
        self,
        laminators: LaminatorRepository,
        laminator_factory: LaminatorFactory,
    ) -> None:
        """Remembers the laminator store.

        :param laminators: the laminators.
        :param laminator_factory: the laminator factory.
        """
        self._laminators = laminators
        self._laminator_factory = laminator_factory

    def laminators(self) -> tuple[Laminator, ...]:
        """Returns every stored laminator.

        :return: the tuple[Laminator, ...] result.
        """
        return self._laminators.take_all()

    def laminator(self, laminator_id: LaminatorID) -> Laminator:
        """Returns one laminator.

        :param laminator_id: id of the laminator.

        :raises LaminatorNotFound: if there is no laminator.

        :return: the Laminator result.
        """
        return self._laminators.take(laminator_id)

    def create_laminator(
        self,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> LaminatorID:
        """Inserts a new laminator; the store assigns the id.

        :param name: the name.
        :param startup: the startup.
        :param kind: roll or packet.

        :return: the LaminatorID result.
        """
        laminator = self._laminator_factory.new(name, startup, kind)
        self._laminators.save(laminator)
        return laminator.id

    def replace_laminator(
        self,
        laminator_id: LaminatorID,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> None:
        """Overwrites non-id fields of an existing laminator after take.

        :param laminator_id: id of the laminator to update.
        :param name: new display name.
        :param startup: new startup price.
        :param kind: new roll or packet kind.

        :raises LaminatorNotFound: if there is no laminator with this id.
        """
        entity = self._laminators.take(laminator_id)
        entity.replace(name, startup, kind)
        self._laminators.replace(entity)

    def delete_laminator(self, laminator_id: LaminatorID) -> None:
        """Removes a laminator.

        :param laminator_id:

        :raises LaminatorNotFound: if there is no laminator.
        :raises LaminatorInUse: if another row still references this laminator.
        """
        self._laminators.delete(laminator_id)