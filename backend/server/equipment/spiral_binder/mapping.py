"""Maps spiral binder catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.equipment.spiral_binder.dto import (
    SpiralBinderDto,
    SpiralBinderWriteDto,
)

__all__ = [
    "spiral_binder_to_dto",
    "spiral_binder_from_dto",
    "spiral_binder_from_write_dto",
    "spiral_binder_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def spiral_binder_to_dto(binder: SpiralBinder) -> SpiralBinderDto:
    """Maps spiral binder to DTO."""
    return SpiralBinderDto(
        id=binder.id.value,
        name=binder.name,
        startup=str(binder.startup.amount),
    )


def spiral_binder_from_dto(dto: SpiralBinderDto) -> SpiralBinder:
    """Parses spiral binder DTO."""
    return SpiralBinder(
        id=SpiralBinderID(dto.id),
        name=dto.name,
        startup=_money(dto.startup),
    )


def spiral_binder_from_write_dto(
    dto: SpiralBinderWriteDto,
) -> tuple[str, Money]:
    """Parses spiral binder write DTO."""
    return dto.name, _money(dto.startup)


def spiral_binder_replace_from_dto(
    binder_id: int,
    dto: SpiralBinderDto,
) -> SpiralBinder:
    """Builds spiral binder for replace."""
    parsed = spiral_binder_from_dto(dto)
    return replace(parsed, id=SpiralBinderID(binder_id))