"""Target size in millimeters."""

from dataclasses import dataclass

from backend.new_core.catalog.value import ValueObject
from backend.new_core.errors import InvalidInput


__all__ = ["Format"]


@dataclass(frozen=True, slots=True)
class Format(ValueObject):
    """Value Object. The name and the height and width of a target, in millimeters.
    """

    name: str
    height: int
    width: int

    def __post_init__(self) -> None:
        """Rejects a negative side.

        :raises InvalidInput: if height is below zero, or if width is
        below zero. Both failures are reported together.
        """
        reasons: list[str] = []
        if self.height <= 0:
            reasons.append(
                f"высота должна быть положительной, высота={self.height} мм",
            )
        if self.width <= 0:
            reasons.append(
                f"ширина должна быть положительной, ширина={self.width} мм",
            )
        if reasons:
            raise InvalidInput(
                subject="Format",
                reason=reasons,
            )

    def space(self) -> int:
        """Returns the target area in square millimeters.

        :return: height times width.
        """
        return self.height * self.width
