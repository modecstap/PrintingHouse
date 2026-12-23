"""Maps cutter catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.server.equipment.cutter.dto import CutterDto, CutterWriteDto

__all__ = [
    "cutter_to_dto",
    "cutter_from_dto",
    "cutter_from_write_dto",
    "cutter_replace_from_dto",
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


def cutter_from_dto(dto: CutterDto) -> Cutter:
    """Handles cutter from dto.

    :param dto: the dto.

    :return: the Cutter result.
    """
    return Cutter(id=CutterID(dto.id), name=dto.name, max_stack=dto.max_stack)


def cutter_from_write_dto(dto: CutterWriteDto) -> tuple[str, int]:
    """Handles cutter from write dto.

    :param dto: the dto.

    :return: the tuple[str, int] result.
    """
    return dto.name, dto.max_stack


def cutter_replace_from_dto(cutter_id: int, dto: CutterDto) -> Cutter:
    """Handles cutter replace from dto.

    :param cutter_id: id of the cutter.
    :param dto: the dto.

    :return: the Cutter result.
    """
    parsed = cutter_from_dto(dto)
    return replace(parsed, id=CutterID(cutter_id))