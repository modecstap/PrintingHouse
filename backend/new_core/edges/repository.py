"""Edges catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.errors import (
    CatalogIdOccupied,
    CatalogNotFound,
    CatalogStoreOperation,
    StillReferenced,
)
from backend.new_core.value import ValueRepository
from backend.new_core.edges.edges import Edges


__all__ = [
    "EdgesNotFound",
    "EdgesInUse",
    "EdgesRepository",
    "EdgesTripleExists",
]


class EdgesTripleExists(CatalogIdOccupied):
    """Reports that this name, bleeds, and spacing triple is already stored."""

    def __init__(self, edges: Edges) -> None:
        """Builds the repository error text.

        :param edges: the occupied edges value.
        """
        super().__init__(
            f"new: вылеты уже есть, name={edges.name}, "
            f"bleeds={edges.bleeds}, spacing={edges.spacing}",
        )


class EdgesNotFound(CatalogNotFound):
    """Reports that there is no catalog row matching this edges value."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        edges: Edges,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param edges: the missing edges value.
        """
        super().__init__(
            f"{operation}: вылетов нет, name={edges.name}, "
            f"bleeds={edges.bleeds}, spacing={edges.spacing}",
        )




class EdgesInUse(StillReferenced):
    """Reports that another row still references this edges."""

    def __init__(self, edges: Edges) -> None:
        """Builds the repository error text.

        :param edges: the value still referenced elsewhere.
        """
        super().__init__(f"delete: вылеты используются, name={edges.name}, bleeds={edges.bleeds}, spacing={edges.spacing}")


class EdgesRepository(ValueRepository[Edges], Protocol):
    """Value catalog. Loads edges values; matching is by name, bleeds, and spacing."""

    def new(self, edges: Edges) -> None:
        """Stores this edges value or rejects a duplicate.

        :param edges: the edges value.

        :raises EdgesTripleExists: if this triple is already stored.
        """

    def delete(self, edges: Edges) -> None:
        """Removes the row matching this edges value.

        :param edges:

        :raises EdgesNotFound: if there is no matching row.
        :raises EdgesInUse: if another row still references this edges.
        """
