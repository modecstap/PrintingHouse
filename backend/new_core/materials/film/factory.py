"""Builds film catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film.film import (
    Film,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = ["FilmFactory"]


class FilmFactory:
    """Allocates film ids and builds films."""

    def __init__(self, films: FilmRepository) -> None:
        """Initializes this instance.

        :param films: the films.
        """
        self._films = films

    def new(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> Film:
        """Builds a film with a generated id and validated birth fields.

        :param name: the name.
        :param price: the price.
        :param density: the density value object.
        :param coating: catalog coating for this film.
        :param kind: roll or packet.
        :param format: packet size; must be ``None`` for roll.

        :raises InvalidInput: when fields disagree with ``kind`` or name is blank.

        :return: ``RollFilm`` or ``PacketFilm``.
        """
        film_id = self._films.next_id()
        if kind is LaminateKind.ROLL:
            if format is not None:
                raise InvalidInput(
                    subject="RollFilm",
                    reason="у рулонной плёнки не должно быть формата",
                )
            return RollFilm(
                id=film_id,
                name=stripped_required_name(name, "RollFilm"),
                price=price,
                density=density,
                coating=coating,
            )
        if format is None:
            raise InvalidInput(
                subject="PacketFilm",
                reason="у пакетной плёнки должен быть формат",
            )
        return PacketFilm(
            id=film_id,
            name=stripped_required_name(name, "PacketFilm"),
            price=price,
            density=density,
            coating=coating,
            format=format,
        )

    @classmethod
    def rehydrate(
        cls,
        id: FilmID,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> Film:  # pylint: disable=redefined-builtin
        """Rebuilds film from persisted fields without allocating an id.

        :param id: stored film id.
        :param name: stored name.
        :param price: stored price.
        :param density: stored density.
        :param coating: stored coating.
        :param kind: roll or packet.
        :param format: packet format columns; ``None`` when packet data is missing.

        :return: film, marked corrupt when stored shape violates birth invariants.
        """
        if kind is LaminateKind.ROLL:
            film = RollFilm(
                id=id,
                name=name,
                price=price,
                density=density,
                coating=coating,
            )
            if not name.strip() or format is not None:
                film.mark_corrupt()
            return film
        packet_format = format if format is not None else Format("пакет", 1, 1)
        film = PacketFilm(
            id=id,
            name=name,
            price=price,
            density=density,
            coating=coating,
            format=packet_format,
        )
        if not name.strip() or format is None:
            film.mark_corrupt()
        return film