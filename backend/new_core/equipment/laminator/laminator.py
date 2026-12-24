"""A laminator and its startup price."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values import Money


__all__ = [
    "LaminatorID",
    "Laminator",
]

@dataclass(frozen=True, slots=True)
class LaminatorID:
    """Value Object. Identity of a laminator entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "laminator id",
                f"id меньше 0, id={self.value}",
            )


class Laminator:
    """Entity. A laminator and its startup price."""

    def __init__(
        self,
        id: LaminatorID,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> None:
        """Builds a laminator from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param startup: startup price as stored.
        :param kind: roll or packet laminate kind as stored.
        """
        self._id = id
        self._name = name
        self._startup = startup
        self._kind = kind
        self._corrupt = False

    @property
    def id(self) -> LaminatorID:
        """Stable identifier of this laminator."""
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
    def kind(self) -> LaminateKind:
        """Roll or packet laminate kind."""
        return self._kind

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, startup: Money, kind: LaminateKind) -> None:
        """Updates name, startup, and kind while keeping id.

        :param name: new display name.
        :param startup: new startup price.
        :param kind: new roll or packet kind.

        :raises InvalidInput: when the stripped name is empty.
        """
        self._name = stripped_required_name(name, "laminator")
        self._startup = startup
        self._kind = kind

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Laminator):
            return NotImplemented
        return self.id == other.id