"""Maps laminator catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.equipment.laminator.dto import LaminatorDto, LaminatorWriteDto

__all__ = [
    "laminator_to_dto",
    "laminator_from_dto",
    "laminator_from_write_dto",
    "laminator_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def laminator_to_dto(laminator: Laminator) -> LaminatorDto:
    """Handles laminator to dto.

    :param laminator: the laminator.

    :return: the LaminatorDto result.
    """
    return LaminatorDto(
        id=laminator.id.value,
        name=laminator.name,
        startup=str(laminator.startup.amount),
        kind=laminator.kind.value,
    )


def laminator_from_dto(dto: LaminatorDto) -> Laminator:
    """Handles laminator from dto.

    :param dto: the dto.

    :return: the Laminator result.
    """
    return Laminator(
        id=LaminatorID(dto.id),
        name=dto.name,
        startup=_money(dto.startup),
        kind=LaminateKind(dto.kind),
    )


def laminator_from_write_dto(
    dto: LaminatorWriteDto,
) -> tuple[str, Money, LaminateKind]:
    """Handles laminator from write dto.

    :param dto: the dto.

    :return: name, startup, and kind from the DTO.
    """
    return dto.name, _money(dto.startup), LaminateKind(dto.kind)


def laminator_replace_from_dto(
        laminator_id: int,
        dto: LaminatorDto) -> Laminator:
    """Handles laminator replace from dto.

    :param laminator_id: id of the laminator.
    :param dto: the dto.

    :return: the Laminator result.
    """
    parsed = laminator_from_dto(dto)
    return replace(parsed, id=LaminatorID(laminator_id))