"""Builds pricing strategies for run operations from catalog repositories."""

from __future__ import annotations

from backend.new_core.pricing.cut_pricing import CutPricing
from backend.new_core.pricing.die_cut_pricing import DieCutPricing
from backend.new_core.pricing.laminate_pricing import LaminatePricing
from backend.new_core.pricing.print_pricing import PrintPricing
from backend.new_core.pricing.strategy import PricingStrategy
from backend.new_core.equipment.cutter import CutterRepository
from backend.new_core.equipment.laminator import LaminatorRepository
from backend.new_core.equipment.printer import PrinterRepository
from backend.new_core.materials.film import FilmRepository
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.personal.cutter_operator import (
    CutterOperatorRepository,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperatorRepository,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperatorRepository,
)
from backend.new_core.personal.press_operator import (
    PressOperatorRepository,
)
from backend.new_core.errors import CatalogNotFound, InvalidInput
from backend.new_core.order.print_run.errors import UnsupportedRunOperation
from backend.new_core.order.print_run.print_run import PrintRun


__all__ = ["PricingStrategyFactory"]

class PricingStrategyFactory:  # pylint: disable=too-many-instance-attributes
    """Resolves catalog rows and builds one pricing strategy per operation."""

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        printers: PrinterRepository,
        press_operators: PressOperatorRepository,
        laminators: LaminatorRepository,
        laminator_operators: LaminatorOperatorRepository,
        cutters: CutterRepository,
        cutter_operators: CutterOperatorRepository,
        die_cut_operators: DieCutterOperatorRepository,
        films: FilmRepository,
    ) -> None:
        # Eight independent catalog repositories, one per priced resource.
        """Initializes this instance.

        :param printers: the printers.
        :param press_operators: the press operators.
        :param laminators: the laminators.
        :param laminator_operators: the laminator operators.
        :param cutters: the cutters.
        :param cutter_operators: the cutter operators.
        :param die_cut_operators: the die cut operators.
        :param films: the films.
        """
        self._printers = printers
        self._press_operators = press_operators
        self._laminators = laminators
        self._laminator_operators = laminator_operators
        self._cutters = cutters
        self._cutter_operators = cutter_operators
        self._die_cut_operators = die_cut_operators
        self._films = films

    def create(self, operation: object, print_run: PrintRun) -> PricingStrategy:
        """Builds the pricing strategy for one run operation.

        :param operation: the operation.
        :param print_run: the print run.

        :raises CatalogNotFound: if a catalog id from the operation is missing.
        :raises UnsupportedRunOperation: if the operation type is not supported.

        :return: the PricingStrategy result.
        """
        if isinstance(operation, Print):
            return self._print_pricing(operation, print_run)
        if isinstance(operation, Laminate):
            return self._laminate_pricing(operation, print_run)
        if isinstance(operation, Cut):
            return self._cut_pricing(operation, print_run)
        if isinstance(operation, DieCut):
            return self._die_cut_pricing(operation, print_run)
        raise UnsupportedRunOperation(type(operation).__name__)

    def _print_pricing(
            self,
            operation: Print,
            print_run: PrintRun) -> PrintPricing:
        """Handles print pricing.

        :param operation: the operation.
        :param print_run: the print run.

        :return: the PrintPricing result.
        """
        chroma = print_run.chroma
        if chroma is None:
            raise InvalidInput("print_run", "нет хромы для печати")
        return PrintPricing(
            printer=self._printers.take(operation.printer_id),
            operator=self._press_operators.take(operation.operator_id),
            chroma=chroma,
            print_run=print_run,
            times=print_run.operations[operation],
        )

    def _laminate_pricing(
        self,
        operation: Laminate,
        print_run: PrintRun,
    ) -> LaminatePricing:
        """Handles laminate pricing.

        :param operation: the operation.
        :param print_run: the print run.

        :return: the LaminatePricing result.
        """
        lamination = print_run.lamination
        if lamination is None:
            raise InvalidInput("print_run", "нет режима ламинации")
        return LaminatePricing(
            laminator=self._laminators.take(operation.laminator_id),
            operator=self._laminator_operators.take(operation.operator_id),
            lamination=lamination,
            film=self._films.take(operation.film),
            print_run=print_run,
            times=print_run.operations[operation],
        )

    def _cut_pricing(self, operation: Cut, print_run: PrintRun) -> CutPricing:
        """Handles cut pricing.

        :param operation: the operation.
        :param print_run: the print run.

        :return: the CutPricing result.
        """
        self._cutters.take(operation.cutter_id)
        return CutPricing(
            operator=self._cutter_operators.take(operation.operator_id),
            print_run=print_run,
            times=print_run.operations[operation],
        )

    def _die_cut_pricing(
        self,
        operation: DieCut,
        print_run: PrintRun,
    ) -> DieCutPricing:
        """Handles die cut pricing.

        :param operation: the operation.
        :param print_run: the print run.

        :return: the DieCutPricing result.
        """
        return DieCutPricing(
            operator=self._die_cut_operators.take(operation.operator_id),
            print_run=print_run,
            times=print_run.operations[operation],
        )
