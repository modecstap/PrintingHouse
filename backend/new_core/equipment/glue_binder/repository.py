"""GlueBinder catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.equipment.glue_binder.glue_binder import GlueBinder, GlueBinderID


__all__ = [
    "GlueBinderIdOccupied",
    "GlueBinderNotFound",
    "GlueBinderInUse",
    "GlueBinderRepository",
]

GlueBinderStoreOperation = Literal["save"]


class GlueBinderIdOccupied(CatalogIdOccupied):
    """Reports that a клеевая машина id is already stored."""

    def __init__(
        self,
        operation: GlueBinderStoreOperation,
        entity_id: GlueBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: клеевая машина уже есть, id={entity_id.value}",
        )


class GlueBinderNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: GlueBinderID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: клеевой машины нет, id={entity_id.value}")




class GlueBinderInUse(StillReferenced):
    """Reports that another row still references this glue binder."""

    def __init__(self, entity_id: GlueBinderID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: клеевая машина используется, id={entity_id.value}")


class GlueBinderRepository(EntityRepository[GlueBinder, GlueBinderID], Protocol):
    """Entity repository. Loads and stores glue_binders by identity."""

    def take(self, entity_id: GlueBinderID) -> GlueBinder:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises GlueBinderNotFound: if there is no row.
        :raises GlueBinderInUse: if another row still references this glue binder.
"""
        ...

    def take_all(self) -> tuple[GlueBinder, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> GlueBinderID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: GlueBinder) -> None:
        """Stores the row under its id.

        :param entity:

        :raises GlueBinderIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: GlueBinder) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises GlueBinderNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: GlueBinderID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises GlueBinderNotFound: if there is no row.
        :raises GlueBinderInUse: if another row still references this catalog row.
        """
        ...
