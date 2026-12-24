"""Value object: one run's list of operation pricing strategies."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.pricing.cost_report import CostReport
from backend.new_core.pricing.strategy import PricingStrategy
from backend.new_core.materials.sheet import Sheet
from backend.new_core.order.print_run import PrintRun
from backend.new_core.values import Percent


__all__ = ["RunEstimate"]


@dataclass(frozen=True, slots=True)
class RunEstimate:
    """Pricing strategies for one print run, with one validated press run."""

    _strategies: tuple[PricingStrategy, ...]
    _run: PrintRun
    _press_sheet: Sheet
    _parts_markup: Percent = Percent(0)

    @classmethod
    def create(
            cls,
            strategies: Sequence[PricingStrategy],
            *,
            run: PrintRun | None = None,
            press_sheet: Sheet,
            parts_markup: Percent = Percent(0),
    ) -> RunEstimate:
        """Builds an estimate from strategies and optionally pins the run.

        :param strategies: the strategies.
        :param run: the run.
        :param press_sheet: catalog sheet for imposition layout on the run.
        :param parts_markup: the parts markup.

        :raises ValueError: if strategies disagree on the run, or both are empty

        :return: the RunEstimate result.
        """
        if strategies:
            resolved = strategies[0].run()
            for strategy in strategies[1:]:
                if strategy.run().id != resolved.id:
                    raise ValueError("All estimates must be for the same run.")
        elif run is None:
            raise ValueError(
                "Run estimate needs strategies or an explicit run.")
        else:
            resolved = run

        return cls(
            _strategies=tuple(strategies),
            _run=resolved,
            _press_sheet=press_sheet,
            _parts_markup=parts_markup,
        )

    def sheet_report(self) -> CostReport:
        """Returns the operation cost of one press target with markups.

        :raises InvalidInput: if the run prints no press sheets.

        :return: the CostReport result.
        """
        report = CostReport.zero()
        for strategy in self._strategies:
            report += strategy.report()
        spreads = self._run.imposition_count(self._press_sheet)
        if spreads <= 0:
            raise InvalidInput(
                "print_run",
                "печатных листов 0, "
                f"необходимое количество={self._run.page_needed}",
            )
        report = report / spreads
        return report.apply_markup(self._parts_markup)

    def page_report(self) -> CostReport:
        """Returns the press-target cost divided across the target sheets.

        :raises InvalidInput: if the run prints no press sheets or pages.

        :return: the CostReport result.
        """
        pages = min(self.targets_on_imposition(), self._run.page_needed)
        if pages <= 0:
            raise InvalidInput(
                "print_run",
                "печатных листов 0, "
                f"необходимое количество={self._run.page_needed}",
            )
        return self.sheet_report() / pages

    def targets_on_imposition(self) -> int:
        """Returns block sheets that sit on one press sheet.

        :return: the int result.
        """
        return self._run.imposition.page_on_count(self._press_sheet)