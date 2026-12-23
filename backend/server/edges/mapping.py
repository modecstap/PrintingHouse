"""Maps edges catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.edges import Edges
from backend.server.edges.dto import EdgesDto

__all__ = ["edges_from_dto", "edges_to_dto"]


def edges_from_dto(dto: EdgesDto) -> Edges:
    """Handles edges from dto.

    :param dto: the dto.

    :return: the Edges result.
    """
    return Edges(name=dto.name, bleeds=dto.bleeds, spacing=dto.spacing)


def edges_to_dto(edges: Edges) -> EdgesDto:
    """Handles edges to dto.

    :param edges: the edges row.

    :return: the EdgesDto result.
    """
    return EdgesDto(
        name=edges.name,
        bleeds=edges.bleeds,
        spacing=edges.spacing,
    )