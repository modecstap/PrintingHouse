"""Catalog films: roll (meterage) and packet (fixed format)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import ClassVar

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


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

    def __init__(
        self,
        id: FilmID,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
    ) -> None:
        """Builds film from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param price: catalog price.
        :param density: film thickness value.
        :param coating: catalog coating.
        """
        self._id = id
        self._name = name
        self._price = price
        self._density = density
        self._coating = coating
        self._corrupt = False

    @property
    def id(self) -> FilmID:
        """Stable identifier of this film."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def price(self) -> Money:
        """Catalog price."""
        return self._price

    @property
    def density(self) -> FilmDensity:
        """Film thickness."""
        return self._density

    @property
    def coating(self) -> Coating:
        """Catalog coating."""
        return self._coating

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Film):
            return NotImplemented
        return self.id == other.id

    @abstractmethod
    def replace(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> None:
        """Updates non-id fields while keeping subclass kind."""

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


class RollFilm(Film):
    """Roll film priced per meter along the press sheet long side."""

    kind: ClassVar[LaminateKind] = LaminateKind.ROLL

    def replace(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> None:
        """Updates roll film fields; kind and format must stay roll-shaped.

        :raises InvalidInput: when kind or format disagree with roll film.
        """
        if kind is not LaminateKind.ROLL:
            raise InvalidInput("RollFilm", "нельзя сменить тип плёнки")
        if format is not None:
            raise InvalidInput(
                subject="RollFilm",
                reason="у рулонной плёнки не должно быть формата",
            )
        self._name = stripped_required_name(name, "RollFilm")
        self._price = price
        self._density = density
        self._coating = coating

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
        del target
        return True


class PacketFilm(Film):
    """Packet film with a fixed size; one packet per lamination pass."""

    kind: ClassVar[LaminateKind] = LaminateKind.PACKET

    def __init__(
        self,
        id: FilmID,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        format: Format,
    ) -> None:
        """Builds packet film with a fixed laminating size.

        :param format: packet size.
        """
        super().__init__(id, name, price, density, coating)
        self._format = format

    @property
    def format(self) -> Format:
        """Fixed packet size."""
        return self._format

    def replace(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> None:
        """Updates packet film fields; kind must stay packet and format is required.

        :raises InvalidInput: when kind is not packet or format is missing.
        """
        if kind is not LaminateKind.PACKET:
            raise InvalidInput("PacketFilm", "нельзя сменить тип плёнки")
        if format is None:
            raise InvalidInput(
                subject="PacketFilm",
                reason="у пакетной плёнки должен быть формат",
            )
        self._name = stripped_required_name(name, "PacketFilm")
        self._price = price
        self._density = density
        self._coating = coating
        self._format = format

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