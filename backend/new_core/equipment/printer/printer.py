"""A printer: its startup and the price of each ink."""

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money


__all__ = [
    "PrinterID",
    "PrinterPrices",
    "Printer",
]

@dataclass(frozen=True, slots=True)
class PrinterID:
    """Value Object. Identity of a printer entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "printer id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True)
class PrinterPrices:  # pylint: disable=too-few-public-methods
    """Ink startup and per-channel prices; the fields are the value."""

    startup: Money
    cyan: Money
    magenta: Money
    yellow: Money
    black: Money


class Printer:
    """Entity. A printer: its startup and the price of each ink."""

    def __init__(self, id: PrinterID, name: str, prices: PrinterPrices) -> None:
        """Builds a printer from persisted or in-memory field values.

        :param id: stable identity.
        :param name: display name as stored.
        :param prices: ink startup and per-channel prices as stored.
        """
        self._id = id
        self._name = name
        self._prices = prices
        self._corrupt = False

    @property
    def id(self) -> PrinterID:
        """Stable identifier of this printer."""
        return self._id

    @property
    def name(self) -> str:
        """Display name."""
        return self._name

    @property
    def prices(self) -> PrinterPrices:
        """Ink startup and per-channel prices."""
        return self._prices

    @property
    def is_corrupt(self) -> bool:
        """Whether persisted data failed birth invariants on load."""
        return self._corrupt

    def replace(self, name: str, prices: PrinterPrices) -> None:
        """Updates name and prices while keeping id.

        :param name: new display name.
        :param prices: new ink prices.

        :raises InvalidInput: when the stripped name is empty.
        """
        self._name = stripped_required_name(name, "printer")
        self._prices = prices

    def mark_corrupt(self) -> None:
        """Marks the row as failing birth invariants when rehydrated from a record."""
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Printer):
            return NotImplemented
        return self.id == other.id