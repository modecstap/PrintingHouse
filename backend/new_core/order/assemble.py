"""Build print runs from page operations and validate against specifications."""

from __future__ import annotations

from collections.abc import Callable, Mapping

from backend.new_core.errors import InvalidInput
from backend.new_core.equipment.cutter.repository import CutterRepository
from backend.new_core.imposition import Imposition
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.order.order import Order
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.product import Lamination, PageSpecification

__all__ = ["assemble_print_runs", "validate_page_operations"]


def validate_page_operations(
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


def assemble_print_runs(
    order: Order,
    productions: Mapping[PageSpecification, PageOperations],
    cutters: CutterRepository,
    *,
    allocate_print_run_id: Callable[[], PrintRunID] | None = None,
) -> list[PrintRun]:
    """Builds one print run per product page and returns them in page order.

    :param order: the order being assembled.
    :param productions: page operations keyed by specification.
    :param cutters: cutter catalog for cut stack height.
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
        validate_page_operations(ops, spec)
        page_needed = order.count * order.product.printed_pieces(spec)
        run = PrintRun(next_id(), imposition, page_needed)
        if ops.print is not None:
            run.print(ops.print, spec.chroma)
        if ops.laminate is not None:
            run.laminate(ops.laminate, spec.lamination)
        if ops.die_cut is not None:
            run.die_cut(ops.die_cut)
        if ops.cut is not None:
            cutter = cutters.take(ops.cut.cutter_id)
            run.cut(ops.cut, cutter.max_stack)
        runs.append(run)
    return runs