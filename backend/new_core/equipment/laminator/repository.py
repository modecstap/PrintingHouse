"""Laminator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, CatalogStoreOperation, StillReferenced
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.laminator.laminator import Laminator, LaminatorID

__all__ = [
    "LaminatorIdOccupied",
    "LaminatorNotFound",
    "LaminatorInUse",
    "LaminatorRepository",
]

LaminatorStoreOperation = Literal["save"]


class LaminatorIdOccupied(CatalogIdOccupied):
    """Reports that a laminator id is already stored."""

    def __init__(
        self,
        operation: LaminatorStoreOperation,
        laminator_id: LaminatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param laminator_id: id of the laminator.
        """
        super().__init__(
            f"{operation}: ламинатор уже есть, id={laminator_id.value}",
        )




class LaminatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        laminator_id: LaminatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param laminator_id: id of the row.
        """
        super().__init__(f"{operation}: ламинатора нет, id={laminator_id.value}")



class LaminatorInUse(StillReferenced):
    """Reports that another row still references this laminator."""

    def __init__(self, laminator_id: LaminatorID) -> None:
        """Builds the repository error text.

        :param laminator_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: ламинатор используется, id={laminator_id.value}")


class LaminatorRepository(EntityRepository[Laminator, LaminatorID], Protocol):
    """Entity repository. Loads and stores laminators by identity."""

    def take(self, laminator_id: LaminatorID) -> Laminator:
        """Returns the laminator with this id.

        :param laminator_id: id of the laminator.

        :raises LaminatorNotFound: if there is no laminator.
        :raises LaminatorInUse: if another row still references this laminator.
"""
        ...

    def take_all(self) -> tuple[Laminator, ...]:
        """Returns every stored laminator.
"""
        ...

    def next_id(self) -> LaminatorID:
        """Returns the next laminator id from the store sequence.
"""
        ...

    def save(self, laminator: Laminator) -> None:
        """Stores the laminator under its id.

        :param laminator:

        :raises LaminatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, laminator: Laminator) -> None:
        """Overwrites non-id fields of an existing laminator.

        :param laminator:

        :raises LaminatorNotFound: if there is no laminator with this id.
        """
        ...

    def delete(self, laminator_id: LaminatorID) -> None:
        """Removes the laminator with this id.

        :param laminator_id:

        :raises LaminatorNotFound: if there is no laminator.
        :raises LaminatorInUse: if another row still references this catalog row.
        """
        ...
