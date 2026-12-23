"""Edges value-catalog use cases."""

from __future__ import annotations

from backend.new_core.edges.edges import Edges
from backend.new_core.edges.repository import EdgesRepository, EdgesInUse


__all__ = ["EdgesCatalog"]


class EdgesCatalog:
    """Loads, creates, and deletes edges values."""

    def __init__(self, edges: EdgesRepository) -> None:
        """Remembers the edges store.

        :param edges: the edges repository.
        """
        self._edges = edges

    def edges_rows(self) -> tuple[Edges, ...]:
        """Returns every stored edges row with a non-empty name.

        :return: the tuple[Edges, ...] result.
        """
        return tuple(
            edge
            for edge in self._edges.all()
            if edge.name != ""
        )

    def create_edges(self, edges: Edges) -> None:
        """Inserts a new catalog row identified by its field values.

        :param edges: the edges value.

        :raises EdgesTripleExists: if this triple is already stored.
        """
        self._edges.new(edges)

    def delete_edges(self, edges: Edges) -> None:
        """Removes the catalog row matching this edges value.

        :param edges:

        :raises EdgesNotFound: if there is no matching row.
        :raises EdgesInUse: if another row still references this edges.
        """
        self._edges.delete(edges)
