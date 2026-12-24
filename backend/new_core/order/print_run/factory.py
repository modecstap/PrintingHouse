"""Builds print runs from page operations and restores persisted runs."""

from __future__ import annotations

from collections.abc import Mapping

from backend.new_core.errors import InvalidInput
from backend.new_core.equipment.cutter import CutterRepository
from backend.new_core.equipment.laminator import LaminatorRepository
from backend.new_core.imposition import Imposition
from backend.new_core.materials.film import FilmRepository
from backend.new_core.materials.sheet import SheetRepository
from backend.new_core.operations.laminate import (
    reject_incompatible_lamination,
)
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations import PageOperations
from backend.new_core.operations.print import Print
from backend.new_core.operations import RunOperation
from backend.new_core.order.print_run.print_run import (
    PrintRun,
    PrintRunID,
    press_sheet_count,
)
from backend.new_core.product import Lamination, PageSpecification, Product

__all__ = ["PrintRunFactory"]


class PrintRunFactory:
    """Validates page operations and assembles or restores print runs."""

    def __init__(
        self,
        cutters: CutterRepository,
        films: FilmRepository,
        laminators: LaminatorRepository,
        sheets: SheetRepository,
    ) -> None:
        """Initializes this instance.

        :param cutters: cutter catalog for cut stack height on live assembly.
        :param films: film catalog for lamination compatibility checks.
        :param laminators: laminator catalog for lamination compatibility checks.
        :param sheets: press sheet catalog for layout and validation.
        """
        self._cutters = cutters
        self._films = films
        self._laminators = laminators
        self._sheets = sheets

    def validate_page_operations(
        self,
        operations: PageOperations,
        specification: PageSpecification,
    ) -> None:
        """Rejects page operations that cannot produce this specification.

        :param operations: equipment and materials for one page.
        :param specification: the page specification.

        :raises InvalidInput: if paper or finishing does not match the specification.
        :raises SheetNotFound: if the press sheet id is missing.
        """
        sheet = self._sheets.take(operations.press_sheet)
        reasons: list[str] = []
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
        sheet = self._sheets.take(imposition.press_sheet)
        if page_needed < 0:
            raise InvalidInput(
                "print_run",
                f"необходимое количество меньше 0, количество={page_needed}",
            )
        page_on_count = imposition.page_on_count(sheet)
        if page_on_count <= 0:
            raise InvalidInput(
                subject="Imposition",
                reason=(
                    "на печатный лист влезает "
                    f"{imposition.count(sheet)} целевых листов"
                ),
            )
        if press_sheet_count(page_needed, page_on_count) <= 0:
            raise InvalidInput(
                "print_run",
                "печатных листов 0, "
                f"необходимое количество={page_needed}",
            )
        run = PrintRun(
            run_id,
            imposition,
            page_needed,
            page_target=specification.target,
        )
        if operations.print is not None:
            run.print(operations.print, specification.chroma, sheet=sheet)
        if operations.laminate is not None:
            run.laminate(
                operations.laminate,
                specification.lamination,
                sheet=sheet,
            )
        if operations.die_cut is not None:
            run.die_cut(operations.die_cut, sheet=sheet)
        if operations.cut is not None:
            cutter = self._cutters.take(operations.cut.cutter_id)
            run.cut(operations.cut, cutter.max_stack, sheet=sheet)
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
            run._apply_stored_operation(
                operation,
                times,
                chroma=chroma,
                lamination=lamination,
            )
        return run

    def assemble_print_runs(
        self,
        product: Product,
        count: int,
        productions: Mapping[PageSpecification, PageOperations],
        starting_run_id: int,
    ) -> tuple[tuple[PrintRun, ...], int]:
        """Builds one print run per product page and returns them in page order.

        :param product: the product being assembled.
        :param count: order copy count.
        :param productions: page operations keyed by specification.
        :param starting_run_id: first local print run id to assign.

        :raises InvalidInput: if production keys do not match product pages or
            operations do not match a page specification.

        :return: assembled print runs in product page order and the next free id.
        """
        if set(productions) != set(product.pages):
            raise InvalidInput(
                subject="order",
                reason="настройки производства не совпадают со страницами",
            )

        next_id = starting_run_id
        runs: list[PrintRun] = []
        for spec in product.pages:
            ops = productions[spec]
            spread = product.press_spread(spec)
            imposition = Imposition(
                spread=spread,
                press_sheet=ops.press_sheet,
                edges=spec.edges,
            )
            sheet = self._sheets.take(ops.press_sheet)
            page_needed = count * product.printed_pieces(spec)
            if page_needed < 0:
                raise InvalidInput(
                    "print_run",
                    f"необходимое количество меньше 0, количество={page_needed}",
                )
            page_on_count = imposition.page_on_count(sheet)
            if page_on_count <= 0:
                raise InvalidInput(
                    subject="Imposition",
                    reason=(
                        "на печатный лист влезает "
                        f"{imposition.count(sheet)} целевых листов"
                    ),
                )
            if press_sheet_count(page_needed, page_on_count) <= 0:
                raise InvalidInput(
                    "print_run",
                    "печатных листов 0, "
                    f"необходимое количество={page_needed}",
                )
            run_id = PrintRunID(next_id)
            next_id += 1
            run = self.create_from_page_operations(
                run_id,
                imposition,
                page_needed,
                spec,
                ops,
            )
            runs.append(run)
        return tuple(runs), next_id