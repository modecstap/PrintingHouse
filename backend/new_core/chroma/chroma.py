"""Print color mode: catalog row with CMYK fill percents."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.name import stripped_required_name
from backend.new_core.values import Percent


__all__ = [
    "Chroma",
]


@dataclass(frozen=True, slots=True)
class Chroma:
    """Value Object. Name and CMYK fill percents."""

    name: str
    cyan: Percent
    magenta: Percent
    yellow: Percent
    black: Percent

    def __post_init__(self) -> None:
        """Rejects an empty name.

        :raises InvalidInput: if the name is blank after strip.
        """
        object.__setattr__(
            self,
            "name",
            stripped_required_name(self.name, "Chroma"),
        )