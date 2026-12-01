"""Cost of one die cut on a press target."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.personal.die_cutter_operator import DieCutterOperator
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.values.money import Money


__all__ = ["DieCutPricing"]

@dataclass(frozen=True, slots=True)
class DieCutPricing:
    """Prices die cutting from operator salary only."""

    operator: DieCutterOperator
    print_run: PrintRun
    times: int

    def report(self) -> CostReport:
        """Handles report.

        :return: the CostReport result.
        """
        return CostReport(
            material=Money.zero(),
            work=self.operator.salary_by_operation * self.times,
            startup=Money.zero(),
            markup=Money.zero(),
        )

    def run(self) -> PrintRun:
        """Handles run.

        :return: the PrintRun result.
        """
        return self.print_run
