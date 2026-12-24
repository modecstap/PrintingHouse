"""Spring catalog: bobbin (price per meter) and strip (price and length)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import ClassVar

from backend.new_core.errors import InvalidInput
from backend.new_core.values import Money


__all__ = [
    "SpringID",
    "SpringKind",
    "Spring",
    "BobbinSpring",
    "StripSpring",
]


class SpringKind(Enum):
    """Catalog kind for JSON and storage."""

    BOBBIN = "BOBBIN"
    STRIP = "STRIP"


@dataclass(frozen=True, slots=True)
class SpringID:
    """Value Object. Identity of a spring entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "spring id",
                f"id меньше 0, id={self.value}",
            )


class Spring(ABC):
    """Catalog spring. Subclasses compute binding material from length in mm."""

    kind: ClassVar[SpringKind]

    def __init__(
        self,
        id: SpringID,
        name: str,
        price: Money,
        diameter: int,
    ) -> None:
        """Builds spring from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param price: catalog price.
        :param diameter: spring diameter in millimeters.
        """
        self._id = id
        self._name = name
        self._price = price
        self._diameter = diameter
        self._corrupt = False

    @property
    def id(self) -> SpringID:
        """Stable identifier of this spring."""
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
    def diameter(self) -> int:
        """Spring diameter in millimeters."""
        return self._diameter

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Spring):
            return NotImplemented
        return self.id == other.id

    @abstractmethod
    def replace(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> None:
        """Updates non-id fields while keeping subclass kind."""

    @abstractmethod
    def material_for_length(self, binding_length_mm: int) -> Money:
        """Returns material cost for one product at the given binding length.

        :param binding_length_mm: binding edge length in millimeters.

        :return: non-negative material money for one product.
        """


def _canonical_spring_name(raw: str, subject: str) -> str:
    """Strips and rejects a blank spring name.

    :param raw: raw name from the caller.

    :param subject: InvalidInput subject for rejections.

    :raises InvalidInput: when the name is empty after strip.

    :return: stripped non-empty name.
    """
    stripped = raw.strip()
    if not stripped:
        raise InvalidInput(
            subject=subject,
            reason="имя не задано",
        )
    return stripped


def _require_positive_diameter(diameter: int, subject: str) -> None:
    """Rejects non-positive spring diameter.

    :param diameter: diameter in millimeters.

    :param subject: InvalidInput subject for rejections.

    :raises InvalidInput: when diameter is not positive.
    """
    if diameter <= 0:
        raise InvalidInput(
            subject=subject,
            reason=(
                f"диаметр должен быть положительным, диаметр={diameter} мм"
            ),
        )


def _require_positive_strip_length(length: int) -> None:
    """Rejects non-positive strip length.

    :param length: strip length in millimeters.

    :raises InvalidInput: when length is not positive.
    """
    if length <= 0:
        raise InvalidInput(
            subject="StripSpring",
            reason=(
                f"длина должна быть положительной, длина={length} мм"
            ),
        )


class BobbinSpring(Spring):
    """Spring sold by the meter; price is per meter."""

    kind: ClassVar[SpringKind] = SpringKind.BOBBIN

    def replace(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> None:
        """Updates bobbin fields; kind must stay bobbin and length must be absent.

        :raises InvalidInput: when kind or length disagree with bobbin spring.
        """
        if kind is not SpringKind.BOBBIN:
            raise InvalidInput("BobbinSpring", "нельзя сменить тип пружины")
        if length is not None:
            raise InvalidInput(
                subject="BobbinSpring",
                reason="у бабины не должно быть длины",
            )
        self._name = _canonical_spring_name(name, "BobbinSpring")
        self._price = price
        _require_positive_diameter(diameter, "BobbinSpring")
        self._diameter = diameter

    def material_for_length(self, binding_length_mm: int) -> Money:
        """Charges price per meter for the binding length.

        :param binding_length_mm: binding edge length in millimeters.

        :return: ``price * (binding_length_mm / 1000)``.
        """
        meters = Decimal(binding_length_mm) / Decimal(1000)
        return self.price * meters


class StripSpring(Spring):
    """Fixed-length strip; price is for the whole strip."""

    kind: ClassVar[SpringKind] = SpringKind.STRIP

    def __init__(
        self,
        id: SpringID,
        name: str,
        price: Money,
        length: int,
        diameter: int,
    ) -> None:
        """Builds strip spring with a fixed strip length.

        :param length: strip length in millimeters.
        """
        super().__init__(id, name, price, diameter)
        self._length = length

    @property
    def length(self) -> int:
        """Fixed strip length in millimeters."""
        return self._length

    def replace(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> None:
        """Updates strip fields; kind must stay strip and length is required.

        :raises InvalidInput: when kind is not strip or length is missing.
        """
        if kind is not SpringKind.STRIP:
            raise InvalidInput("StripSpring", "нельзя сменить тип пружины")
        if length is None:
            raise InvalidInput(
                subject="StripSpring",
                reason="у полоски должна быть длина",
            )
        self._name = _canonical_spring_name(name, "StripSpring")
        self._price = price
        _require_positive_strip_length(length)
        self._length = length
        _require_positive_diameter(diameter, "StripSpring")
        self._diameter = diameter

    def material_for_length(self, binding_length_mm: int) -> Money:
        """Splits the strip into whole pieces along the binding length.

        :param binding_length_mm: binding edge length in millimeters.

        :raises InvalidInput: when the strip is shorter than one binding length.

        :return: strip price divided by the number of whole pieces.
        """
        pieces = self.length // binding_length_mm
        if pieces == 0:
            raise InvalidInput(
                subject="StripSpring",
                reason=(
                    "полоска короче переплёта, "
                    f"длина полоски={self.length} мм, "
                    f"длина переплёта={binding_length_mm} мм"
                ),
            )
        return self.price / pieces