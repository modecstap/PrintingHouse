"""Film surface finish name from the coating value catalog."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.value import ValueObject


__all__ = ["Coating"]


@dataclass(frozen=True, slots=True)
class Coating(ValueObject):
    """Value Object. Catalog coating identified only by name."""

    name: str

    def __post_init__(self) -> None:
        """Strips the name and rejects blank values.

        :raises InvalidInput: when the name is empty or whitespace-only.
        """
        stripped = self.name.strip()
        if not stripped:
            raise InvalidInput(
                subject="Coating",
                reason="покрытие не задано",
            )
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)