"""A брошюровщик and its startup price."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.values.money import Money


__all__ = [
    "SpiralBinderID",
    "SpiralBinder",
]


@dataclass(frozen=True, slots=True)
class SpiralBinderID:
    """Value Object. Identity of a spiral binder entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "spiral binder id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class SpiralBinder:
    """Entity. A брошюровщик and its startup price."""

    id: SpiralBinderID
    name: str
    startup: Money

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        stripped = self.name.strip()
        if not stripped:
            raise InvalidInput(
                subject="spiral_binder",
                reason="название не задано",
            )
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)
