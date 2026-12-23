"""SpiralOperator catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.personal.spiral_operator.spiral_operator import SpiralOperator, SpiralOperatorID


__all__ = [
    "SpiralOperatorIdOccupied",
    "SpiralOperatorNotFound",
    "SpiralOperatorInUse",
    "SpiralOperatorRepository",
]

SpiralOperatorStoreOperation = Literal["save"]


class SpiralOperatorIdOccupied(CatalogIdOccupied):
    """Reports that a оператор пружины id is already stored."""

    def __init__(
        self,
        operation: SpiralOperatorStoreOperation,
        entity_id: SpiralOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: оператор пружины уже есть, id={entity_id.value}",
        )


class SpiralOperatorNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: SpiralOperatorID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: оператора пружины нет, id={entity_id.value}")




class SpiralOperatorInUse(StillReferenced):
    """Reports that another row still references this spiral operator."""

    def __init__(self, entity_id: SpiralOperatorID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: оператор пружины используется, id={entity_id.value}")


class SpiralOperatorRepository(EntityRepository[SpiralOperator, SpiralOperatorID], Protocol):
    """Entity repository. Loads and stores spiral_operators by identity."""

    def take(self, entity_id: SpiralOperatorID) -> SpiralOperator:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises SpiralOperatorNotFound: if there is no row.
        :raises SpiralOperatorInUse: if another row still references this spiral operator.
"""
        ...

    def take_all(self) -> tuple[SpiralOperator, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> SpiralOperatorID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: SpiralOperator) -> None:
        """Stores the row under its id.

        :param entity:

        :raises SpiralOperatorIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: SpiralOperator) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises SpiralOperatorNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: SpiralOperatorID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises SpiralOperatorNotFound: if there is no row.
        :raises SpiralOperatorInUse: if another row still references this catalog row.
        """
        ...
