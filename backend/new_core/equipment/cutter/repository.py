"""Cutter catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, CatalogStoreOperation, StillReferenced
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.cutter.cutter import Cutter, CutterID

__all__ = [
    "CutterIdOccupied",
    "CutterNotFound",
    "CutterInUse",
    "CutterRepository",
]

CutterStoreOperation = Literal["save"]


class CutterIdOccupied(CatalogIdOccupied):
    """Reports that a cutter id is already stored."""

    def __init__(
        self,
        operation: CutterStoreOperation,
        cutter_id: CutterID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param cutter_id: id of the cutter.
        """
        super().__init__(
            f"{operation}: резак уже есть, id={cutter_id.value}",
        )




class CutterNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        cutter_id: CutterID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param cutter_id: id of the row.
        """
        super().__init__(f"{operation}: резака нет, id={cutter_id.value}")



class CutterInUse(StillReferenced):
    """Reports that another row still references this cutter."""

    def __init__(self, cutter_id: CutterID) -> None:
        """Builds the repository error text.

        :param cutter_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: резак используется, id={cutter_id.value}")


class CutterRepository(EntityRepository[Cutter, CutterID], Protocol):
    """Entity repository. Loads and stores cutters by identity."""

    def take(self, cutter_id: CutterID) -> Cutter:
        """Returns the cutter with this id.

        :param cutter_id: id of the cutter.

        :raises CutterNotFound: if there is no cutter.
        :raises CutterInUse: if another row still references this cutter.
"""
        ...

    def take_all(self) -> tuple[Cutter, ...]:
        """Returns every stored cutter.
"""
        ...

    def next_id(self) -> CutterID:
        """Returns the next cutter id from the store sequence.
"""
        ...

    def save(self, cutter: Cutter) -> None:
        """Stores the cutter under its id.

        :param cutter:

        :raises CutterIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, cutter: Cutter) -> None:
        """Overwrites non-id fields of an existing cutter.

        :param cutter:

        :raises CutterNotFound: if there is no cutter with this id.
        """
        ...

    def delete(self, cutter_id: CutterID) -> None:
        """Removes the cutter with this id.

        :param cutter_id:

        :raises CutterNotFound: if there is no cutter.
        :raises CutterInUse: if another row still references this catalog row.
        """
        ...
