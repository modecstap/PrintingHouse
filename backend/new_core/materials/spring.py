"""Spring catalog: bobbin (price per meter) and strip (price and length)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import ClassVar

from backend.new_core.errors import InvalidInput
from backend.new_core.values.money import Money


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
    """Value Object. Lookup id assigned by the spring catalog."""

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


@dataclass(frozen=True, slots=True)
class BobbinSpring(Spring):
    """Spring sold by the meter; price is per meter."""

    kind: ClassVar[SpringKind] = SpringKind.BOBBIN

    id: SpringID
    name: str
    price: Money

    def __post_init__(self) -> None:
        """Normalizes the name.

        :raises InvalidInput: when the name is blank.
        """
        canonical = _canonical_spring_name(self.name, "BobbinSpring")
        if canonical != self.name:
            object.__setattr__(self, "name", canonical)

    def material_for_length(self, binding_length_mm: int) -> Money:
        """Charges price per meter for the binding length.

        :param binding_length_mm: binding edge length in millimeters.

        :return: ``price * (binding_length_mm / 1000)``.
        """
        meters = Decimal(binding_length_mm) / Decimal(1000)
        return self.price * meters


@dataclass(frozen=True, slots=True)
class StripSpring(Spring):
    """Fixed-length strip; price is for the whole strip."""

    kind: ClassVar[SpringKind] = SpringKind.STRIP

    id: SpringID
    name: str
    price: Money
    length: int

    def __post_init__(self) -> None:
        """Normalizes the name and checks strip length.

        :raises InvalidInput: when the name is blank or length is not positive.
        """
        canonical = _canonical_spring_name(self.name, "StripSpring")
        if canonical != self.name:
            object.__setattr__(self, "name", canonical)
        if self.length <= 0:
            raise InvalidInput(
                subject="StripSpring",
                reason=(
                    f"длина должна быть положительной, длина={self.length} мм"
                ),
            )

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