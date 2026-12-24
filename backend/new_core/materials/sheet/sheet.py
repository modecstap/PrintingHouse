"""One press sheet: its paper grade and its format."""

from dataclasses import dataclass
from decimal import Decimal

from backend.new_core.errors import InvalidInput
from backend.new_core.values import Money
from backend.new_core.materials.paper import Paper
from backend.new_core.format import Format


__all__ = [
    "SheetID",
    "Sheet",
]

@dataclass(frozen=True, slots=True)
class SheetID:
    """Value Object. Identity of a sheet entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "sheet id",
                f"id меньше 0, id={self.value}",
            )


class Sheet:
    """Entity. Paper grade and format."""

    def __init__(self, id: SheetID, paper: Paper, format: Format) -> None:
        """Builds a sheet from persisted or in-memory field values.

        :param id: stable identity.
        :param paper: paper grade and price.
        :param format: press sheet size.
        """
        self._id = id
        self._paper = paper
        self._format = format

    @property
    def id(self) -> SheetID:
        """Stable identifier of this sheet."""
        return self._id

    @property
    def paper(self) -> Paper:
        """Paper grade and price per kilo."""
        return self._paper

    @property
    def format(self) -> Format:
        """Press sheet size."""
        return self._format

    def replace(self, paper: Paper, format: Format) -> None:
        """Updates paper and format while keeping id.

        :param paper: new paper grade.
        :param format: new press sheet size.
        """
        self._paper = paper
        self._format = format

    def mass_kg(self) -> Decimal:
        """Returns the mass of one sheet in kilograms.

        :return: the Decimal result.
        """
        return (
            Decimal(self.format.width)
            * Decimal(self.format.height)
            / Decimal(1_000_000)
            * Decimal(self.paper.density.value)
            / Decimal(1000)
        )

    def thickness(self) -> Decimal:
        """Returns the thickness of the sheet.

        :return: the Decimal result.
        """
        return self.paper.thickness

    def price(self) -> Money:
        """Returns the price of one sheet.

        :return: the Money result.
        """
        return self.paper.price_per_kilo * self.mass_kg()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Sheet):
            return NotImplemented
        return self.id == other.id