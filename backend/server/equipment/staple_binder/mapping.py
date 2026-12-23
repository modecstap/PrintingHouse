"""Maps staple binder catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.equipment.staple_binder.dto import (
    StapleBinderDto,
    StapleBinderWriteDto,
)

__all__ = [
    "staple_binder_to_dto",
    "staple_binder_from_dto",
    "staple_binder_from_write_dto",
    "staple_binder_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def staple_binder_to_dto(binder: StapleBinder) -> StapleBinderDto:
    """Maps staple binder to DTO."""
    return StapleBinderDto(
        id=binder.id.value,
        name=binder.name,
        startup=str(binder.startup.amount),
    )


def staple_binder_from_dto(dto: StapleBinderDto) -> StapleBinder:
    """Parses staple binder DTO."""
    return StapleBinder(
        id=StapleBinderID(dto.id),
        name=dto.name,
        startup=_money(dto.startup),
    )


def staple_binder_from_write_dto(
    dto: StapleBinderWriteDto,
) -> tuple[str, Money]:
    """Parses staple binder write DTO."""
    return dto.name, _money(dto.startup)


def staple_binder_replace_from_dto(
    binder_id: int,
    dto: StapleBinderDto,
) -> StapleBinder:
    """Builds staple binder for replace."""
    parsed = staple_binder_from_dto(dto)
    return replace(parsed, id=StapleBinderID(binder_id))