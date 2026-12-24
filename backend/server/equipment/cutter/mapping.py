"""Maps cutter catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.equipment.cutter import Cutter
from backend.server.equipment.cutter.dto import CutterDto, CutterWriteDto

__all__ = [
    "cutter_to_dto",
    "cutter_from_write_dto",
]


def cutter_to_dto(cutter: Cutter) -> CutterDto:
    """Handles cutter to dto.

    :param cutter: the cutter.

    :return: the CutterDto result.
    """
    return CutterDto(
        id=cutter.id.value,
        name=cutter.name,
        max_stack=cutter.max_stack)


def cutter_from_write_dto(dto: CutterWriteDto | CutterDto) -> tuple[str, int]:
    """Handles cutter from write dto.

    :param dto: the dto.

    :return: the tuple[str, int] result.
    """
    return dto.name, dto.max_stack