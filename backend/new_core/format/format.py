"""Target size in millimeters."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput


__all__ = ["Format"]


@dataclass(frozen=True, slots=True)
class Format:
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
        stripped_name = self.name.strip()
        if not stripped_name:
            reasons.append("название не задано")
        elif stripped_name != self.name:
            object.__setattr__(self, "name", stripped_name)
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

    def accommodates(self, inner: Format) -> bool:
        """True when ``inner`` fits inside this format in some 90° orientation.

        Name is ignored. Equal sides are allowed.

        :param inner: product or packet size to fit.

        :return: whether outer can cover inner.
        """
        for outer_w, outer_h in (
            (self.width, self.height),
            (self.height, self.width),
        ):
            if outer_w >= inner.width and outer_h >= inner.height:
                return True
        return False
