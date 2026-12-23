"""Maps staple catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.materials.staple.dto import StapleReadDto, StapleWriteDto

__all__ = [
    "staple_to_read_dto",
    "staple_from_write_dto",
    "staple_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def staple_to_read_dto(staple: Staple) -> StapleReadDto:
    """Maps a staple to a read DTO."""
    return StapleReadDto(
        id=staple.id.value,
        name=staple.name,
        price=str(staple.price.amount),
    )


def staple_from_write_dto(dto: StapleWriteDto) -> tuple[str, Money]:
    """Parses staple write DTO."""
    return dto.name, _money(dto.price)


def staple_replace_from_dto(staple_id: int, dto: StapleWriteDto) -> Staple:
    """Builds staple for replace."""
    name, price = staple_from_write_dto(dto)
    return Staple(id=StapleID(staple_id), name=name, price=price)