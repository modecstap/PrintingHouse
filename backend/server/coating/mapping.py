"""Maps coating catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.coating import Coating
from backend.server.coating.dto import CoatingDto

__all__ = ["coating_from_dto", "coating_to_dto"]


def coating_from_dto(dto: CoatingDto) -> Coating:
    """Handles coating from dto.

    :param dto: the dto.

    :return: the Coating result.
    """
    return Coating(name=dto.name)


def coating_to_dto(coating: Coating) -> CoatingDto:
    """Maps a domain coating row to a catalog DTO.

    :param coating: the coating row.

    :return: the CoatingDto result.
    """
    return CoatingDto(name=coating.name)