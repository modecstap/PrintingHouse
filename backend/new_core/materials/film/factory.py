"""Builds film catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.coating.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format.format import Format
from backend.new_core.materials.film.film import (
    Film,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.values.money import Money


__all__ = ["FilmFactory"]


class FilmFactory:
    """Allocates film ids and builds films."""

    def __init__(self, films: FilmRepository) -> None:
        """Initializes this instance.

        :param films: the films.
        """
        self._films = films

    def create(
        self,
        name: str,
        price: Money,
        density: int,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> Film:
        """Builds a film with a generated id.

        :param name: the name.
        :param price: the price.
        :param density: the density.
        :param coating: catalog coating for this film.
        :param kind: roll or packet.
        :param format: packet size; must be ``None`` for roll.

        :raises InvalidInput: when fields disagree with ``kind``.

        :return: ``RollFilm`` or ``PacketFilm``.
        """
        film_id = self._films.next_id()
        film_density = FilmDensity(density)
        if kind is LaminateKind.ROLL:
            if format is not None:
                raise InvalidInput(
                    subject="RollFilm",
                    reason="у рулонной плёнки не должно быть формата",
                )
            return RollFilm(
                id=film_id,
                name=name,
                price=price,
                density=film_density,
                coating=coating,
            )
        if format is None:
            raise InvalidInput(
                subject="PacketFilm",
                reason="у пакетной плёнки должен быть формат",
            )
        return PacketFilm(
            id=film_id,
            name=name,
            price=price,
            density=film_density,
            coating=coating,
            format=format,
        )