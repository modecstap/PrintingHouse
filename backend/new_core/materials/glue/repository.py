"""Glue catalog contract."""

from __future__ import annotations

from typing import Literal, Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.store import EntityRepository
from backend.new_core.materials.glue.glue import Glue, GlueID


__all__ = [
    "GlueIdOccupied",
    "GlueNotFound",
    "GlueInUse",
    "GlueRepository",
]

GlueStoreOperation = Literal["save"]


class GlueIdOccupied(CatalogIdOccupied):
    """Reports that a клей id is already stored."""

    def __init__(
        self,
        operation: GlueStoreOperation,
        entity_id: GlueID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the entity.
        """
        super().__init__(
            f"{operation}: клей уже есть, id={entity_id.value}",
        )


class GlueNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        entity_id: GlueID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param entity_id: id of the row.
        """
        super().__init__(f"{operation}: клея нет, id={entity_id.value}")




class GlueInUse(StillReferenced):
    """Reports that another row still references this glue."""

    def __init__(self, entity_id: GlueID) -> None:
        """Builds the repository error text.

        :param entity_id: the row still referenced elsewhere.
        """
        super().__init__(f"delete: клей используется, id={entity_id.value}")


class GlueRepository(EntityRepository[Glue, GlueID], Protocol):
    """Entity repository. Loads and stores glues by identity."""

    def take(self, entity_id: GlueID) -> Glue:
        """Returns the row with this id.

        :param entity_id: id of the entity.

        :raises GlueNotFound: if there is no row.
        :raises GlueInUse: if another row still references this glue.
"""
        ...

    def take_all(self) -> tuple[Glue, ...]:
        """Returns every stored row.
"""
        ...

    def next_id(self) -> GlueID:
        """Returns the next id from the store sequence.
"""
        ...

    def save(self, entity: Glue) -> None:
        """Stores the row under its id.

        :param entity:

        :raises GlueIdOccupied: if that id is already stored.
        """
        ...

    def replace(self, entity: Glue) -> None:
        """Overwrites non-id fields of an existing row.

        :param entity:

        :raises GlueNotFound: if there is no row with this id.
        """
        ...

    def delete(self, entity_id: GlueID) -> None:
        """Removes the row with this id.

        :param entity_id:

        :raises GlueNotFound: if there is no row.
        :raises GlueInUse: if another row still references this catalog row.
        """
        ...
