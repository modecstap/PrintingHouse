"""How spread cells sit on a press sheet."""

from dataclasses import dataclass
from decimal import Decimal

from backend.new_core.edges import Edges
from backend.new_core.imposition.spread import Spread
from backend.new_core.materials.sheet import Sheet, SheetID


__all__ = ["Imposition"]

@dataclass(frozen=True, slots=True)
class Imposition:
    """Value Object. How spread cells sit on a press sheet,
    including bleeds and spacing.
    """

    spread: Spread
    press_sheet: SheetID
    edges: Edges

    @property
    def bleeds(self) -> int:
        """Bleeds used for layout, in millimeters."""
        return self.edges.bleeds

    @property
    def spacing(self) -> int:
        """Press-sheet margin used for layout, in millimeters."""
        return self.edges.spacing

    def thickness(self, sheet: Sheet) -> Decimal:
        """Handles thickness.

        :param sheet: catalog press sheet for layout.

        :return: the Decimal result.
        """
        return sheet.thickness()

    def count(self, sheet: Sheet) -> int:
        """Returns how many spread cells fit on the press sheet.

        :param sheet: catalog press sheet for layout.

        :return: the int result.
        """
        count_x, count_y = self._axis_counts(sheet)
        return count_x * count_y

    def page_on_count(self, sheet: Sheet) -> int:
        """Returns how many block sheets one press sheet yields.

        :param sheet: catalog press sheet for layout.

        :return: cells on the sheet times sheets in the spread.
        """
        return self.count(sheet) * self.spread.sheet_count

    def cuts(self, sheet: Sheet) -> int:
        """Returns the cut count for the same grid as count.

        :param sheet: catalog press sheet for layout.

        :return: the int result.
        """
        count_x, count_y = self._axis_counts(sheet)
        return (max(0, count_x - 1) + max(0, count_y - 1)) * 2 + 4

    def _axis_counts(self, sheet: Sheet) -> tuple[int, int]:
        """Handles axis counts.

        :param sheet: catalog press sheet for layout.

        :return: the tuple[int, int] result.
        """
        cell_width = self.spread.width + 2 * self.edges.bleeds
        cell_height = self.spread.height + 2 * self.edges.bleeds

        usable_width = sheet.format.width - 2 * self.edges.spacing
        usable_height = sheet.format.height - 2 * self.edges.spacing
        straight_x = usable_width // cell_width
        straight_y = usable_height // cell_height
        turned_x = usable_width // cell_height
        turned_y = usable_height // cell_width

        if straight_x * straight_y > turned_x * turned_y:
            return straight_x, straight_y
        return turned_x, turned_y