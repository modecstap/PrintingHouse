"""Glue sold by the meter; price is per meter."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = [
    "GlueID",
    "Glue",
]


@dataclass(frozen=True, slots=True)
class GlueID:
    """Value Object. Identity of a glue entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "glue id",
                f"id меньше 0, id={self.value}",
            )


class Glue:
    """Entity. Glue sold by the meter; price is per meter."""

    def __init__(self, id: GlueID, name: str, price: Money) -> None:
        """Builds glue from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param price: price per meter.
        """
        self._id = id
        self._name = name
        self._price = price
        self._corrupt = False

    @property
    def id(self) -> GlueID:
        """Stable identifier of this glue."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def price(self) -> Money:
        """Price per meter."""
        return self._price

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, price: Money) -> None:
        """Updates name and price while keeping id.

        :param name: new display name.
        :param price: new price per meter.

        :raises InvalidInput: when the stripped name is empty.
        """
        self._name = stripped_required_name(name, "glue")
        self._price = price

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Glue):
            return NotImplemented
        return self.id == other.id