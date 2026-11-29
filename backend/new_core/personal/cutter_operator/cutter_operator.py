"""The person who runs a cutter, and the salary for one operation."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.personal.name import stripped_required_name
from backend.new_core.values.money import Money


__all__ = [
    "CutterOperatorID",
    "CutterOperator",
]

@dataclass(frozen=True, slots=True)
class CutterOperatorID:
    """Value Object. Identity of a cutter operator entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "cutter operator id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class CutterOperator:
    """Entity. The person who runs a cutter, and the salary for one operation."""

    id: CutterOperatorID
    name: str
    salary_by_operation: Money

    def __post_init__(self) -> None:
        """Validates fields after construction.
        """
        stripped = stripped_required_name(self.name, "cutter operator")
        if stripped != self.name:
            object.__setattr__(self, "name", stripped)
