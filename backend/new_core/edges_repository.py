"""Edges catalog contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.catalog.errors import CatalogNotFound, CatalogStoreOperation

from backend.new_core.catalog.store import ValueCatalog
from backend.new_core.edges import Edges, EdgesID


__all__ = ["EdgesNotFound", "EdgesRepository"]




class EdgesNotFound(CatalogNotFound):
    """Reports that there is no catalog row with this id."""

    def __init__(
        self,
        operation: CatalogStoreOperation,
        edges_id: EdgesID,
    ) -> None:
        """Builds the repository error text.

        :param operation: the operation.
        :param edges_id: id of the row.
        """
        super().__init__(f"{operation}: вылетов нет, id={edges_id.value}")

class EdgesRepository(ValueCatalog, Protocol):
    """Value catalog. Loads edges values; the store assigns the lookup id."""

    def take(self, edges_id: EdgesID) -> Edges:
        """Returns the edges row with this id.

        :param edges_id: id of the edges row.

        :raises EdgesNotFound: if there is no row.
        """
        ...

    def take_all(self) -> tuple[Edges, ...]:
        """Returns every stored edges row."""
        ...

    def add(self, name: str, bleeds: int, spacing: int) -> EdgesID:
        """Inserts this edges value; the store assigns the lookup id.

        :param name: the name.
        :param bleeds: the bleeds.
        :param spacing: the spacing.
        """
        ...

    def replace(self, edges: Edges) -> None:
        """Overwrites non-id fields of an existing row.

        :param edges:

        :raises EdgesNotFound: if there is no row with this id.
        """
        ...

    def delete(self, edges_id: EdgesID) -> None:
        """Removes the row with this id.

        :param edges_id:

        :raises EdgesNotFound: if there is no row.
        """
        ...

    def find_or_add(self, name: str, bleeds: int, spacing: int) -> EdgesID:
        """Returns an existing row matching name/bleeds/spacing or inserts one."""
        ...