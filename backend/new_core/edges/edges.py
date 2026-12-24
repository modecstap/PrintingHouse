"""Bleeds and press-sheet spacing for imposition."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput


__all__ = [
    "Edges",
]


@dataclass(frozen=True, slots=True)
class Edges:
    """Value Object. Name, bleeds, and spacing in millimeters."""

    name: str
    bleeds: int
    spacing: int

    def __post_init__(self) -> None:
        """Rejects negative bleeds or spacing.

        :raises InvalidInput: if bleeds or spacing is below zero. Both
        failures are reported together.
        """
        reasons: list[str] = []
        stripped_name = self.name.strip()
        if not stripped_name:
            reasons.append("название не задано")
        elif stripped_name != self.name:
            object.__setattr__(self, "name", stripped_name)
        if self.bleeds < 0:
            reasons.append(
                f"вылеты меньше 0, вылеты={self.bleeds} мм",
            )
        if self.spacing < 0:
            reasons.append(
                f"поля меньше 0, поля={self.spacing} мм",
            )
        if reasons:
            raise InvalidInput(
                subject="Edges",
                reason=reasons,
            )
