"""Maps film catalog rows to JSON DTOs."""

from __future__ import annotations

from backend.new_core.coating import Coating
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    Film,
    FilmDensity,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.values import Money
from backend.server.coating.mapping import coating_from_dto, coating_to_dto
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.format.mapping import format_from_dto, format_to_dto
from backend.server.materials.film.dto import FilmPacketDto, FilmReadDto, FilmRollDto

__all__ = [
    "film_to_read_dto",
    "film_from_write_dto",
    "film_replace_from_dto",
]


def _money(amount: str) -> Money:
    return Money(decimal_from_amount_str(amount))


def film_to_read_dto(film: Film) -> FilmReadDto:
    """Handles film to read dto.

    :param film: the film.

    :return: the FilmReadDto result.
    """
    if isinstance(film, RollFilm):
        return FilmReadDto(
            id=film.id.value,
            name=film.name,
            kind="ROLL",
            price=str(film.price.amount),
            density=film.density.value,
            coating=coating_to_dto(film.coating),
            format=None,
        )
    assert isinstance(film, PacketFilm)
    return FilmReadDto(
        id=film.id.value,
        name=film.name,
        kind="PACKET",
        price=str(film.price.amount),
        density=film.density.value,
        coating=coating_to_dto(film.coating),
        format=format_to_dto(film.format),
    )


def film_from_write_dto(
    dto: FilmRollDto | FilmPacketDto,
) -> tuple[str, Money, int, Coating, LaminateKind, Format | None]:
    """Handles film from write dto.

    :param dto: the dto.

    :return: name, price, density, coating, kind, and optional packet format.
    """
    coating = coating_from_dto(dto.coating)
    common = (
        dto.name,
        _money(dto.price),
        dto.density,
        coating,
    )
    if isinstance(dto, FilmRollDto):
        return (*common, LaminateKind.ROLL, None)
    return (
        *common,
        LaminateKind.PACKET,
        format_from_dto(dto.format),
    )


def film_replace_from_dto(film_id: int, dto: FilmRollDto | FilmPacketDto) -> Film:
    """Handles film replace from dto.

    :param film_id: id of the film.
    :param dto: the dto.

    :return: the Film result.
    """
    name, price, density, coating, kind, packet_format = film_from_write_dto(dto)
    film_density = FilmDensity(density)
    film_id_obj = FilmID(film_id)
    if kind is LaminateKind.ROLL:
        return RollFilm(
            id=film_id_obj,
            name=name,
            price=price,
            density=film_density,
            coating=coating,
        )
    assert packet_format is not None
    return PacketFilm(
        id=film_id_obj,
        name=name,
        price=price,
        density=film_density,
        coating=coating,
        format=packet_format,
    )