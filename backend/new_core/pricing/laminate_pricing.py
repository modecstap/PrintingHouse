"""Cost of one lamination pass on a press target."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.equipment.laminator import Laminator
from backend.new_core.materials.film import Film
from backend.new_core.materials.sheet import Sheet
from backend.new_core.operations.laminate import (
    reject_incompatible_lamination,
)
from backend.new_core.personal.laminator_operator import LaminatorOperator
from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.product import Lamination
from backend.new_core.order.print_run import PrintRun
from backend.new_core.values import Money


__all__ = ["LaminatePricing"]


@dataclass(frozen=True, slots=True)
class LaminatePricing:
    """Prices film, laminator startup, and operator salary."""

    laminator: Laminator
    operator: LaminatorOperator
    lamination: Lamination
    film: Film
    print_run: PrintRun
    times: int
    sheet: Sheet

    def report(self) -> CostReport:
        """Handles report.

        :return: the CostReport result.
        """
        sides = self.lamination.film_sides()
        if sides == 0:
            return CostReport.zero()
        reject_incompatible_lamination(
            self.film,
            self.laminator,
            self.lamination,
            self.print_run.page_target,
        )
        press_format = self.sheet.format
        return CostReport(
            material=self.film.material_cost(
                press_format=press_format,
                sides=sides,
                times=self.times,
            ),
            work=self.film.work_cost(
                self.operator.salary_by_operation,
                sides=sides,
                times=self.times,
            ),
            startup=self.laminator.startup,
            markup=Money.zero(),
        )

    def run(self) -> PrintRun:
        """Handles run.

        :return: the PrintRun result.
        """
        return self.print_run