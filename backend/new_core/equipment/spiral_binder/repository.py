"""SpiralBinder catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.spiral_binder.spiral_binder import SpiralBinder, SpiralBinderID


__all__ = [
    "SpiralBinderIdOccupied",
    "SpiralBinderNotFound",
    "SpiralBinderInUse",
    "SpiralBinderRepository",
]

SpiralBinderStoreOperation = Literal["save"]


class SpiralBinderIdOccupied(CatalogIdOccupied):
    """Reports that a брошюровщик id is already stored."""

    def __init__(
        self,
        operation: SpiralBinderStoreOperation,
        entity_id: SpiralBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: брошюровщик уже есть, id={entity_id.value}",
        )


class SpiralBinderNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: SpiralBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: брошюровщика нет, id={entity_id.value}")




class SpiralBinderInUse(StillReferenced):
    """Reports that another row still references this spiral binder."""

    def __init__(self, entity_id: SpiralBinderID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: брошюровщик используется, id={entity_id.value}")


class SpiralBinderRepository(EntityRepository[SpiralBinder, SpiralBinderID], Protocol):
    """Entity repository. Loads and stores spiral_binders by identity."""

    def take(self, entity_id: SpiralBinderID) -> SpiralBinder:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises SpiralBinderNotFound: if there is no row.
        :raises SpiralBinderInUse: if another row still references this spiral binder.
"""
        ...

    def take_all(self) -> tuple[SpiralBinder, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> SpiralBinderID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: SpiralBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises SpiralBinderIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: SpiralBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises SpiralBinderNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: SpiralBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises SpiralBinderNotFound: if there is no row.
        :raises SpiralBinderInUse: if another row still references this catalog row.
        """
        ...
