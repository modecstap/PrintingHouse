"""Cost of one print on a press target."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.equipment.printer import Printer
from backend.new_core.personal.press_operator import PressOperator
from backend.new_core.accountant.cost_report import CostReport
from backend.new_core.chroma import Chroma
from backend.new_core.print_run.print_run import PrintRun
from backend.new_core.values.money import Money


__all__ = ["PrintPricing"]

@dataclass(frozen=True, slots=True)
class PrintPricing:
    """Prices one print from paper, ink, salary, and printer startup."""

    printer: Printer
    operator: PressOperator
    chroma: Chroma
    print_run: PrintRun

    def report(self) -> CostReport:
        """Handles report.

        :return: the CostReport result.
        """
        sheet_format = self.print_run.block.imposition.press_sheet.format
        cyan, magenta, yellow, black = self.chroma.consumed_sheets(
            sheet_format,
        )
        printer = self.printer
        prices = printer.prices
        ink = (
            prices.cyan * cyan
            + prices.magenta * magenta
            + prices.yellow * yellow
            + prices.black * black
        )
        paper = self.print_run.block.imposition.press_sheet.price()
        material = paper + ink
        chroma = self.chroma
        if (
            chroma.cyan.value == 0
            and chroma.magenta.value == 0
            and chroma.yellow.value == 0
            and chroma.black.value == 0
        ):
            work = Money.zero()
        else:
            work = self.operator.salary_by_operation

        return CostReport(
            material=material,
            work=work,
            startup=prices.startup / self.print_run.imposition_count(),
            markup=Money.zero(),
        )

    def run(self) -> PrintRun:
        """Handles run.

        :return: the PrintRun result.
        """
        return self.print_run
