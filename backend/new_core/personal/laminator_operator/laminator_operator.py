"""The person who runs a laminator, and the salary for one operation."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = [
    "LaminatorOperatorID",
    "LaminatorOperator",
]

@dataclass(frozen=True, slots=True)
class LaminatorOperatorID:
    """Value Object. Identity of a laminator operator entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "laminator operator id",
                f"id меньше 0, id={self.value}",
            )



class LaminatorOperator:
    """Entity. The person who runs a laminator, and the salary for one operation."""

    def __init__(self, id: LaminatorOperatorID, name: str, salary_by_operation: Money) -> None:
        """Builds operator from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param salary_by_operation: salary for one operation.
        """
        self._id = id
        self._name = name
        self._salary_by_operation = salary_by_operation
        self._corrupt = False

    @property
    def id(self) -> LaminatorOperatorID:
        """Stable identifier of this operator."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def salary_by_operation(self) -> Money:
        """Salary for one operation."""
        return self._salary_by_operation

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, salary_by_operation: Money) -> None:
        """Updates name and salary while keeping id.

        :param name: new display name.
        :param salary_by_operation: new salary for one operation.

        :raises InvalidInput: when the stripped name is empty.
        """
        self._name = stripped_required_name(name, "laminator operator")
        self._salary_by_operation = salary_by_operation

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LaminatorOperator):
            return NotImplemented
        return self.id == other.id
