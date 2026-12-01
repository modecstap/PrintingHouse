"""Cost of one print on a press target."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from backend.new_core.chroma import Chroma
from backend.new_core.equipment.printer import Printer
from backend.new_core.format.format import Format
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.personal.press_operator import PressOperator
from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.values.money import Money


__all__ = ["A4", "PrintPricing", "consumed_sheets"]

A4 = 297 * 210


def consumed_sheets(
    chroma: Chroma,
    sheet_format: Format,
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Returns cyan, magenta, yellow, and black ink shares per press sheet.

    Each share is the channel fraction times the sheet area divided by A4.

    :param chroma: print color mode with CMYK fill percents.
    :param sheet_format: press sheet size, in millimeters.

    :return: cyan, magenta, yellow, and black shares, compared with A4.
    """
    area_ratio = Decimal(sheet_format.space()) / Decimal(A4)
    return (
        chroma.cyan.percent() * area_ratio,
        chroma.magenta.percent() * area_ratio,
        chroma.yellow.percent() * area_ratio,
        chroma.black.percent() * area_ratio,
    )


@dataclass(frozen=True, slots=True)
class PrintPricing:
    """Prices one print from paper, ink, salary, and printer startup."""

    printer: Printer
    operator: PressOperator
    chroma: Chroma
    print_run: PrintRun
    times: int

    def report(self) -> CostReport:
        """Handles report.

        :return: the CostReport result.
        """
        sheet_format = self.print_run.imposition.press_sheet.format
        cyan, magenta, yellow, black = consumed_sheets(
            self.chroma,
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
        paper = self.print_run.imposition.press_sheet.price()
        material = (paper + ink) * self.times
        chroma = self.chroma
        if (
            chroma.cyan.value == 0
            and chroma.magenta.value == 0
            and chroma.yellow.value == 0
            and chroma.black.value == 0
        ):
            work = Money.zero()
        else:
            work = self.operator.salary_by_operation * self.times

        return CostReport(
            material=material,
            work=work,
            startup=prices.startup,
            markup=Money.zero(),
        )

    def run(self) -> PrintRun:
        """Handles run.

        :return: the PrintRun result.
        """
        return self.print_run