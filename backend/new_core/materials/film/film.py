"""Catalog films: roll (meterage) and packet (fixed format)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import ClassVar

from backend.new_core.coating.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format.format import Format
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.values.money import Money


__all__ = [
    "FilmID",
    "LaminateKind",
    "Film",
    "RollFilm",
    "PacketFilm",
]

_FILM_OVERHANG_MM = 30


class LaminateKind(Enum):
    """Shared catalog kind for films and laminators."""

    ROLL = "ROLL"
    PACKET = "PACKET"


@dataclass(frozen=True, slots=True)
class FilmID:
    """Value Object. Identity of a film entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "film id",
                f"id меньше 0, id={self.value}",
            )


class Film(ABC):
    """Catalog film. Subclasses define lamination material and work costs."""

    kind: ClassVar[LaminateKind]

    id: FilmID
    name: str
    price: Money
    density: FilmDensity
    coating: Coating

    @abstractmethod
    def material_cost(
        self,
        *,
        press_format: Format,
        sides: int,
        times: int,
    ) -> Money:
        """Returns film material money for the given press run."""

    @abstractmethod
    def work_cost(
        self,
        salary: Money,
        *,
        sides: int,
        times: int,
    ) -> Money:
        """Returns operator work money for the given run."""

    @abstractmethod
    def covers_target(self, target: Format) -> bool:
        """True when this film can laminate the product target size."""


@dataclass(frozen=True, slots=True)
class RollFilm(Film):
    """Roll film priced per meter along the press sheet long side."""

    kind: ClassVar[LaminateKind] = LaminateKind.ROLL

    id: FilmID
    name: str
    price: Money
    density: FilmDensity
    coating: Coating

    def material_cost(
        self,
        *,
        press_format: Format,
        sides: int,
        times: int,
    ) -> Money:
        length_m = (
            Decimal(max(press_format.width, press_format.height) + _FILM_OVERHANG_MM)
            / Decimal(1000)
        )
        return self.price * length_m * sides * times

    def work_cost(
        self,
        salary: Money,
        *,
        sides: int,
        times: int,
    ) -> Money:
        return salary * sides * times

    def covers_target(self, target: Format) -> bool:
        return True


@dataclass(frozen=True, slots=True)
class PacketFilm(Film):
    """Packet film with a fixed size; one packet per lamination pass."""

    kind: ClassVar[LaminateKind] = LaminateKind.PACKET

    id: FilmID
    name: str
    price: Money
    density: FilmDensity
    coating: Coating
    format: Format

    def material_cost(
        self,
        *,
        press_format: Format,
        sides: int,
        times: int,
    ) -> Money:
        del press_format, sides
        return self.price * times

    def work_cost(
        self,
        salary: Money,
        *,
        sides: int,
        times: int,
    ) -> Money:
        del sides
        return salary * times

    def covers_target(self, target: Format) -> bool:
        return self.format.accommodates(target)