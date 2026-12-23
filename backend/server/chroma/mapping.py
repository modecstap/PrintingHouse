"""Maps chroma catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.chroma import Chroma
from backend.new_core.values import Percent
from backend.server.chroma.dto import ChromaDto

__all__ = ["chroma_from_dto", "chroma_to_dto"]


def chroma_from_dto(dto: ChromaDto) -> Chroma:
    """Handles chroma from dto.

    :param dto: the dto.

    :return: the Chroma result.
    """
    return Chroma(
        name=dto.name,
        cyan=Percent(dto.cyan),
        magenta=Percent(dto.magenta),
        yellow=Percent(dto.yellow),
        black=Percent(dto.black),
    )


def chroma_to_dto(chroma: Chroma) -> ChromaDto:
    """Maps a domain chroma row to a catalog DTO.

    :param chroma: the chroma row.

    :return: the ChromaDto result.
    """
    return ChromaDto(
        name=chroma.name,
        cyan=chroma.cyan.value,
        magenta=chroma.magenta.value,
        yellow=chroma.yellow.value,
        black=chroma.black.value,
    )