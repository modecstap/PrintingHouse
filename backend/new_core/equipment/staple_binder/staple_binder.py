"""A скобосшиватель and its startup price."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = [
    "StapleBinderID",
    "StapleBinder",
]


@dataclass(frozen=True, slots=True)
class StapleBinderID:
    """Value Object. Identity of a staple binder entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "staple binder id",
                f"id меньше 0, id={self.value}",
            )


class StapleBinder:
    """Entity. A скобосшиватель and its startup price."""

    def __init__(self, id: StapleBinderID, name: str, startup: Money) -> None:
        """Builds staple binder from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param startup: startup price.
        """
        self._id = id
        self._name = name
        self._startup = startup
        self._corrupt = False

    @property
    def id(self) -> StapleBinderID:
        """Stable identifier of this staple binder."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def startup(self) -> Money:
        """Startup price."""
        return self._startup

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, startup: Money) -> None:
        """Updates name and startup while keeping id.

        :param name: new display name.
        :param startup: new startup price.

        :raises InvalidInput: when the stripped name is empty.
        """
        self._name = stripped_required_name(name, "staple_binder")
        self._startup = startup

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StapleBinder):
            return NotImplemented
        return self.id == other.id