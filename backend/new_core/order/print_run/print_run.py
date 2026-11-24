"""One press run for a page specification."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.order.production import ProductionSetup
from backend.new_core.page_specification import PageSpecification
from backend.new_core.order.print_run.imposition import Imposition
from backend.new_core.values.percent import Percent


__all__ = [
    "PrintRunID",
    "PrintRun",
]


@dataclass(frozen=True, slots=True)
class PrintRunID:
    """Value Object. Stable identifier of one press run."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "print run id",
                f"id меньше 0, id={self.value}",
            )


_WASTE_ALLOWANCE = Percent(3)


class PrintRun:
    """Entity. A press run identified by PrintRunID within its order."""

    def __init__(
            self,
            id: PrintRunID,  # pylint: disable=redefined-builtin
            page_needed: int,
            specification: PageSpecification,
            production: ProductionSetup,
            press_target: Format | None = None,
    ) -> None:
        """Initializes this instance.

        :param id: the id.
        :param page_needed: how many press pieces the run must yield; a
            page, or a staple spread when imposition uses one.
        :param specification: the specification.
        :param production: the production.
        :param press_target: imposition cell format; defaults to the page.

        :raises InvalidInput: if page_needed is below zero or the run
            prints no press sheets.
        """
        self.id = id
        self.page_needed = page_needed
        self.specification = specification
        self.production = production
        imposition_target = (
            press_target
            if press_target is not None
            else specification.target
        )
        self.imposition = Imposition(
            target=imposition_target,
            press_sheet=production.print.sheet,
            edges=specification.edges,
        )

        if self.page_needed < 0:
            raise InvalidInput(
                "print_run",
                f"необходимое количество меньше 0, количество={
                    self.page_needed}",
            )

        if self.imposition_count() <= 0:
            raise InvalidInput(
                "print_run",
                "печатных листов 0, "
                f"необходимое количество={self.page_needed}",
            )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PrintRun):
            return NotImplemented
        return (
            self.id == other.id
            and self.page_needed == other.page_needed
            and self.specification == other.specification
            and self.production == other.production
        )

    def production_count(self) -> int:
        """Returns how many target sheets the run produces.

        :return: the int result.
        """
        return self.imposition_count() * self.imposition.count()

    def imposition_count(self) -> int:
        """Returns how many press sheets the run prints.

        :raises InvalidInput: if a cell side is zero, or if the press sheet

        :return: the int result.
        """
        sheets = (
            Decimal(self.page_needed)
            * _WASTE_ALLOWANCE.factor()
            / Decimal(self.imposition.count())
        ).to_integral_value(rounding=ROUND_CEILING)
        return int(sheets)
