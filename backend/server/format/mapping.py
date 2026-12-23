"""Maps format catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.server.format.dto import FormatDto

__all__ = ["format_from_dto", "format_to_dto"]


def format_from_dto(dto: FormatDto) -> Format:
    """Handles format from dto.

    :param dto: the dto.

    :return: the Format result.
    """
    return Format(name=dto.name, height=dto.height, width=dto.width)


def format_to_dto(fmt: Format) -> FormatDto:
    """Handles format to dto.

    :param fmt: the fmt.

    :return: the FormatDto result.
    """
    return FormatDto(name=fmt.name, height=fmt.height, width=fmt.width)