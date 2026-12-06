"""A laminator and its startup price."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.film.film import LaminateKind
from backend.new_core.values.money import Money


__all__ = [
    "LaminatorID",
    "Laminator",
]

@dataclass(frozen=True, slots=True)
class LaminatorID:
    """Value Object. Identity of a laminator entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "laminator id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class Laminator:
    """Entity. A laminator and its startup price."""

    id: LaminatorID
    name: str
    startup: Money
    kind: LaminateKind

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        stripped = self.name.strip()
        if not stripped:
            raise InvalidInput(
                subject="laminator",
                reason="название не задано",
            )
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)
