"""The оператор пружины, and the salary for one operation."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.personal.name import stripped_required_name
from backend.new_core.values.money import Money


__all__ = [
    "SpiralOperatorID",
    "SpiralOperator",
]


@dataclass(frozen=True, slots=True)
class SpiralOperatorID:
    """Value Object. Identity of a spiral operator entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "spiral operator id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class SpiralOperator:
    """Entity. The оператор пружины, and the salary for one operation."""

    id: SpiralOperatorID
    name: str
    salary_by_operation: Money

    def __post_init__(self) -> None:
        """Validates fields after construction.
        """
        stripped = stripped_required_name(self.name, "spiral_operator")
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)
