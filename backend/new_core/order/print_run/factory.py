"""Builds print runs from page operations and restores persisted runs."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

from backend.new_core.errors import InvalidInput
from backend.new_core.equipment.cutter.repository import CutterRepository
from backend.new_core.equipment.laminator.repository import LaminatorRepository
from backend.new_core.imposition import Imposition
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.operations.laminate.compatibility import (
    reject_incompatible_lamination,
)
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID

if TYPE_CHECKING:
    from backend.new_core.order.order import Order
from backend.new_core.product import Lamination, PageSpecification

__all__ = ["PrintRunFactory"]


class PrintRunFactory:
    """Validates page operations and assembles or restores print runs."""

    def __init__(
        self,
        cutters: CutterRepository,
        films: FilmRepository,
        laminators: LaminatorRepository,
    ) -> None:
        """Initializes this instance.

        :param cutters: cutter catalog for cut stack height on live assembly.
        :param films: film catalog for lamination compatibility checks.
        :param laminators: laminator catalog for lamination compatibility checks.
        """
        self._cutters = cutters
        self._films = films
        self._laminators = laminators

    def validate_page_operations(
        self,
        operations: PageOperations,
        specification: PageSpecification,
    ) -> None:
        """Rejects page operations that cannot produce this specification.

        :param operations: equipment and materials for one page.
        :param specification: the page specification.

        :raises InvalidInput: if paper or finishing does not match the specification.
        """
        reasons: list[str] = []
        sheet = operations.press_sheet
        sheet_type = sheet.paper.type
        spec_type = specification.paper_type
        if sheet_type != spec_type:
            reasons.append(
                "тип бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_type.value}, лист={sheet_type.value}",
            )
        sheet_density = sheet.paper.density
        spec_density = specification.paper_density
        if sheet_density != spec_density:
            reasons.append(
                "плотность бумаги листа не совпадает со спецификацией, "
                f"спецификация={spec_density.value} г/м², "
                f"лист={sheet_density.value} г/м²",
            )
        needs_laminate = specification.lamination in (
            Lamination.ONE_ZERO,
            Lamination.ONE_ONE,
        )
        if specification.lamination is Lamination.DONT and operations.laminate is not None:
            reasons.append("при ламинации «Нет» операции ламинации нет")
        if needs_laminate and operations.laminate is None:
            reasons.append("нет ламинации")
        if not specification.die_cut and operations.die_cut is not None:
            reasons.append("при высечке «Нет» операции высечки нет")
        if specification.die_cut and operations.die_cut is None:
            reasons.append("при высечке «Да» нет оператора")
        if reasons:
            raise InvalidInput(subject="print_run", reason=reasons)
        if operations.laminate is not None:
            film = self._films.take(operations.laminate.film)
            laminator = self._laminators.take(operations.laminate.laminator_id)
            reject_incompatible_lamination(
                film,
                laminator,
                specification.lamination,
                specification.target,
            )

    def create_from_page_operations(
        self,
        run_id: PrintRunID,
        imposition: Imposition,
        page_needed: int,
        specification: PageSpecification,
        operations: PageOperations,
    ) -> PrintRun:
        """Builds one print run from live page operations.

        :param run_id: id for the new run.
        :param imposition: imposition for the run.
        :param page_needed: how many finished pages the run must yield.
        :param specification: page specification being produced.
        :param operations: equipment and materials for the page.

        :raises InvalidInput: if operations do not match the specification.
        :raises CatalogNotFound: if a cutter id is missing.

        :return: the assembled print run.
        """
        self.validate_page_operations(operations, specification)
        run = PrintRun(
            run_id,
            imposition,
            page_needed,
            page_target=specification.target,
        )
        if operations.print is not None:
            run.print(operations.print, specification.chroma)
        if operations.laminate is not None:
            run.laminate(operations.laminate, specification.lamination)
        if operations.die_cut is not None:
            run.die_cut(operations.die_cut)
        if operations.cut is not None:
            cutter = self._cutters.take(operations.cut.cutter_id)
            run.cut(operations.cut, cutter.max_stack)
        return run

    def restore_from_stored_operations(
        self,
        run_id: PrintRunID,
        imposition: Imposition,
        page_needed: int,
        specification: PageSpecification,
        operations: Mapping[RunOperation, int],
    ) -> PrintRun:
        """Rebuilds one print run from persisted operation counts.

        :param run_id: stored run id.
        :param imposition: imposition for the run.
        :param page_needed: how many finished pages the run must yield.
        :param specification: page specification for chroma and lamination.
        :param operations: stored operations with persisted times.

        :return: the restored print run.
        """
        run = PrintRun(
            run_id,
            imposition,
            page_needed,
            page_target=specification.target,
        )
        for operation, times in operations.items():
            chroma = (
                specification.chroma
                if isinstance(operation, Print)
                else None
            )
            lamination = (
                specification.lamination
                if isinstance(operation, Laminate)
                else None
            )
            run.restore(
                operation,
                times,
                chroma=chroma,
                lamination=lamination,
            )
        return run

    def assemble_print_runs(
        self,
        order: Order,
        productions: Mapping[PageSpecification, PageOperations],
        *,
        allocate_print_run_id: Callable[[], PrintRunID] | None = None,
    ) -> list[PrintRun]:
        """Builds one print run per product page and returns them in page order.

        :param order: the order being assembled.
        :param productions: page operations keyed by specification.
        :param allocate_print_run_id: optional id allocator; defaults to order counter.

        :raises InvalidInput: if production keys do not match product pages or
            operations do not match a page specification.

        :return: assembled print runs in product page order.
        """
        if set(productions) != set(order.product.pages):
            raise InvalidInput(
                subject="order",
                reason="настройки производства не совпадают со страницами",
            )

        def next_id() -> PrintRunID:
            if allocate_print_run_id is not None:
                return allocate_print_run_id()
            return order.allocate_print_run_id()

        runs: list[PrintRun] = []
        for spec in order.product.pages:
            ops = productions[spec]
            spread = order.product.press_spread(spec)
            imposition = Imposition(
                spread=spread,
                press_sheet=ops.press_sheet,
                edges=spec.edges,
            )
            page_needed = order.count * order.product.printed_pieces(spec)
            run = self.create_from_page_operations(
                next_id(),
                imposition,
                page_needed,
                spec,
                ops,
            )
            runs.append(run)
        return runs