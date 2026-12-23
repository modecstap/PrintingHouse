"""StapleBinder catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.staple_binder.staple_binder import StapleBinder, StapleBinderID


__all__ = [
    "StapleBinderIdOccupied",
    "StapleBinderNotFound",
    "StapleBinderInUse",
    "StapleBinderRepository",
]

StapleBinderStoreOperation = Literal["save"]


class StapleBinderIdOccupied(CatalogIdOccupied):
    """Reports that a скобосшиватель id is already stored."""

    def __init__(
        self,
        operation: StapleBinderStoreOperation,
        entity_id: StapleBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: скобосшиватель уже есть, id={entity_id.value}",
        )


class StapleBinderNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: StapleBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: скобосшивателя нет, id={entity_id.value}")




class StapleBinderInUse(StillReferenced):
    """Reports that another row still references this staple binder."""

    def __init__(self, entity_id: StapleBinderID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: скобосшиватель используется, id={entity_id.value}")


class StapleBinderRepository(EntityRepository[StapleBinder, StapleBinderID], Protocol):
    """Entity repository. Loads and stores staple_binders by identity."""

    def take(self, entity_id: StapleBinderID) -> StapleBinder:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises StapleBinderNotFound: if there is no row.
        :raises StapleBinderInUse: if another row still references this staple binder.
"""
        ...

    def take_all(self) -> tuple[StapleBinder, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> StapleBinderID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: StapleBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises StapleBinderIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: StapleBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises StapleBinderNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: StapleBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises StapleBinderNotFound: if there is no row.
        :raises StapleBinderInUse: if another row still references this catalog row.
        """
        ...
