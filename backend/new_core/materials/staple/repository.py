"""Staple catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.materials.staple.staple import Staple, StapleID


__all__ = [
    "StapleIdOccupied",
    "StapleNotFound",
    "StapleInUse",
    "StapleRepository",
]

StapleStoreOperation = Literal["save"]


class StapleIdOccupied(CatalogIdOccupied):
    """Reports that a скоба id is already stored."""

    def __init__(
        self,
        operation: StapleStoreOperation,
        entity_id: StapleID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: скоба уже есть, id={entity_id.value}",
        )


class StapleNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: StapleID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: скобы нет, id={entity_id.value}")




class StapleInUse(StillReferenced):
    """Reports that another row still references this staple."""

    def __init__(self, entity_id: StapleID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: скоба используется, id={entity_id.value}")


class StapleRepository(EntityRepository[Staple, StapleID], Protocol):
    """Entity repository. Loads and stores staples by identity."""

    def take(self, entity_id: StapleID) -> Staple:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises StapleNotFound: if there is no row.
        :raises StapleInUse: if another row still references this staple.
"""
        ...

    def take_all(self) -> tuple[Staple, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> StapleID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: Staple) -> None:
        """Stores the row under its id.

        :param entity:

        :raises StapleIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: Staple) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises StapleNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: StapleID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises StapleNotFound: if there is no row.
        :raises StapleInUse: if another row still references this catalog row.
        """
        ...
