"""Builds material catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.materials.film import Film
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.materials.film_repository import FilmRepository
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet import Sheet
from backend.new_core.materials.sheet_repository import SheetRepository
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring_repository import SpringRepository
from backend.new_core.errors import InvalidInput
from backend.new_core.values.money import Money


__all__ = [
    "SheetFactory",
    "FilmFactory",
    "SpringFactory",
]


class SheetFactory:
    """Allocates sheet ids and builds sheets."""

    def __init__(self, sheets: SheetRepository) -> None:
        """Initializes this instance.

        :param sheets: the sheets.
        """
        self._sheets = sheets

    def create(self, paper: Paper, sheet_format: Format) -> Sheet:
        """Builds a sheet with a generated id.

        :param paper: the paper.
        :param sheet_format: the sheet format.

        :return: the Sheet result.
        """
        return Sheet(
            id=self._sheets.next_id(),
            paper=paper,
            format=sheet_format,
        )


class FilmFactory:
    """Allocates film ids and builds films."""

    def __init__(self, films: FilmRepository) -> None:
        """Initializes this instance.

        :param films: the films.
        """
        self._films = films

    def create(self, name: str, price: Money, density: int) -> Film:
        """Builds a film with a generated id.

        :param name: the name.
        :param price: the price.
        :param density: the density.

        :return: the Film result.
        """
        return Film(
            id=self._films.next_id(),
            name=name,
            price=price,
            density=FilmDensity(density),
        )


class SpringFactory:
    """Allocates spring ids and builds springs."""

    def __init__(self, springs: SpringRepository) -> None:
        """Initializes this instance.

        :param springs: the springs.
        """
        self._springs = springs

    def create(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
    ) -> BobbinSpring | StripSpring:
        """Builds a spring with a generated id.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.

        :raises InvalidInput: when fields disagree with ``kind``.

        :return: ``BobbinSpring`` or ``StripSpring``.
        """
        spring_id = self._springs.next_id()
        if kind is SpringKind.BOBBIN:
            if length is not None:
                raise InvalidInput(
                    subject="BobbinSpring",
                    reason="у бабины не должно быть длины",
                )
            return BobbinSpring(spring_id, name, price)
        if length is None:
            raise InvalidInput(
                subject="StripSpring",
                reason="у полоски должна быть длина",
            )
        return StripSpring(spring_id, name, price, length=length)