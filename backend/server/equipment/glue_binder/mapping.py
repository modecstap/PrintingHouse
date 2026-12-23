"""Maps glue binder catalog rows to JSON DTOs."""

from __future__ import annotations

from dataclasses import replace

from backend.new_core.equipment.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.equipment.glue_binder.dto import GlueBinderDto, GlueBinderWriteDto

__all__ = [
    "glue_binder_to_dto",
    "glue_binder_from_dto",
    "glue_binder_from_write_dto",
    "glue_binder_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def glue_binder_to_dto(binder: GlueBinder) -> GlueBinderDto:
    """Maps glue binder to DTO."""
    return GlueBinderDto(
        id=binder.id.value,
        name=binder.name,
        startup=str(binder.startup.amount),
    )


def glue_binder_from_dto(dto: GlueBinderDto) -> GlueBinder:
    """Parses glue binder DTO."""
    return GlueBinder(
        id=GlueBinderID(dto.id),
        name=dto.name,
        startup=_money(dto.startup),
    )


def glue_binder_from_write_dto(dto: GlueBinderWriteDto) -> tuple[str, Money]:
    """Parses glue binder write DTO."""
    return dto.name, _money(dto.startup)


def glue_binder_replace_from_dto(binder_id: int, dto: GlueBinderDto) -> GlueBinder:
    """Builds glue binder for replace."""
    parsed = glue_binder_from_dto(dto)
    return replace(parsed, id=GlueBinderID(binder_id))