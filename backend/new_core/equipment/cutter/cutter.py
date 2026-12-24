"""A cutter and the tallest stack it can cut."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name


__all__ = [
    "CutterID",
    "Cutter",
]


@dataclass(frozen=True, slots=True)
class CutterID:
    """Value Object. Identity of a cutter entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "cutter id",
                f"id меньше 0, id={self.value}",
            )


def _require_positive_max_stack(max_stack: int) -> None:
    """Rejects a stack height that is not positive.

    :param max_stack: maximum stack height in millimeters.

    :raises InvalidInput: when max_stack is below zero or equals zero.
    """
    if max_stack < 0:
        raise InvalidInput(
            "cutter",
            f"высота стопы меньше 0, высота={max_stack} мм",
        )
    if max_stack == 0:
        raise InvalidInput(
            "cutter",
            f"высота стопы равна 0, высота={max_stack} мм",
        )


class Cutter:
    """Entity. A cutter and the tallest stack it can cut."""

    def __init__(self, id: CutterID, name: str, max_stack: int) -> None:
        """Builds a cutter from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param max_stack: maximum stack height in millimeters as stored.
        """
        self._id = id
        self._name = name
        self._max_stack = max_stack
        self._corrupt = False

    @property
    def id(self) -> CutterID:
        """Stable identifier of this cutter."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def max_stack(self) -> int:
        """Maximum stack height in millimeters."""
        return self._max_stack

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, max_stack: int) -> None:
        """Updates name and max_stack while keeping id.

        :param name: new display name.
        :param max_stack: new maximum stack height in millimeters.

        :raises InvalidInput: when the stripped name is empty or max_stack
        is not positive.
        """
        self._name = stripped_required_name(name, "cutter")
        _require_positive_max_stack(max_stack)
        self._max_stack = max_stack

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Cutter):
            return NotImplemented
        return self.id == other.id