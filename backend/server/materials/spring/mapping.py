"""Maps spring catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.values import Money
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.materials.spring.dto import (
    SpringBobbinDto,
    SpringReadDto,
    SpringStripDto,
)

__all__ = [
    "spring_to_read_dto",
    "spring_from_write_dto",
    "spring_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def spring_to_read_dto(spring: Spring) -> SpringReadDto:
    """Maps a domain spring to a read DTO.

    :param spring: the spring.

    :return: the SpringReadDto result.
    """
    if isinstance(spring, BobbinSpring):
        return SpringReadDto(
            id=spring.id.value,
            name=spring.name,
            kind="BOBBIN",
            price=str(spring.price.amount),
            diameter=spring.diameter,
            length=None,
        )
    assert isinstance(spring, StripSpring)
    return SpringReadDto(
        id=spring.id.value,
        name=spring.name,
        kind="STRIP",
        price=str(spring.price.amount),
        diameter=spring.diameter,
        length=spring.length,
    )


def spring_from_write_dto(
    dto: SpringBobbinDto | SpringStripDto,
) -> tuple[str, Money, SpringKind, int | None, int]:
    """Maps a write DTO to repository arguments.

    :param dto: the dto.

    :return: name, price, kind, optional strip length, and diameter.
    """
    if isinstance(dto, SpringBobbinDto):
        return dto.name, _money(dto.price), SpringKind.BOBBIN, None, dto.diameter
    return dto.name, _money(dto.price), SpringKind.STRIP, dto.length, dto.diameter


def spring_replace_from_dto(
    spring_id: int,
    dto: SpringBobbinDto | SpringStripDto,
) -> BobbinSpring | StripSpring:
    """Builds a full spring value for replace.

    :param spring_id: id from the URL.
    :param dto: the dto.

    :return: ``BobbinSpring`` or ``StripSpring``.
    """
    name, price, kind, length, diameter = spring_from_write_dto(dto)
    sid = SpringID(spring_id)
    if kind is SpringKind.BOBBIN:
        return BobbinSpring(sid, name, price, diameter)
    assert length is not None
    return StripSpring(sid, name, price, length=length, diameter=diameter)