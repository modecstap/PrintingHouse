"""A staple name and its unit price."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.personal.name import stripped_required_name
from backend.new_core.values.money import Money


__all__ = [
    "StapleID",
    "Staple",
]


@dataclass(frozen=True, slots=True)
class StapleID:
    """Value Object. Identity of a staple entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "staple id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True, slots=True)
class Staple:
    """Entity. A staple name and its unit price."""

    id: StapleID
    name: str
    price: Money

    def __post_init__(self) -> None:
        """Validates fields after construction.
        """
        stripped = stripped_required_name(self.name, "staple")
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)
