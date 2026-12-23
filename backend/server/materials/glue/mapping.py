"""Maps glue catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.materials.glue.dto import GlueReadDto, GlueWriteDto

__all__ = [
    "glue_to_read_dto",
    "glue_from_write_dto",
    "glue_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def glue_to_read_dto(glue: Glue) -> GlueReadDto:
    """Maps glue to read DTO."""
    return GlueReadDto(
        id=glue.id.value,
        name=glue.name,
        price=str(glue.price.amount),
    )


def glue_from_write_dto(dto: GlueWriteDto) -> tuple[str, Money]:
    """Parses glue write DTO."""
    return dto.name, _money(dto.price)


def glue_replace_from_dto(glue_id: int, dto: GlueWriteDto) -> Glue:
    """Builds glue for replace."""
    name, price = glue_from_write_dto(dto)
    return Glue(id=GlueID(glue_id), name=name, price=price)