"""Maps order domain objects to HTTP DTOs."""

from __future__ import annotations

from backend.new_core.materials.sheet import SheetRepository
from backend.new_core.order import Order
from backend.new_core.order.pricing import OrderPriceReport
from backend.new_core.errors import InvalidInput
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print
from backend.new_core.order.print_run import PrintRun
from backend.new_core.product import PageSpecification
from backend.new_core.values import Money
from backend.server.materials.sheet.mapping import sheet_to_read_dto
from backend.server.operations.cut.dto import CutOpDto
from backend.server.operations.cut.mapping import cut_to_dto
from backend.server.operations.die_cut.dto import DieCutOpDto
from backend.server.operations.die_cut.mapping import die_cut_to_dto
from backend.server.operations.laminate.dto import LaminateOpDto
from backend.server.operations.laminate.mapping import laminate_to_dto
from backend.server.operations.print.dto import PrintOpDto
from backend.server.operations.print.mapping import print_to_dto
from backend.server.order.dto import OrderDto, OrderReportDto
from backend.server.product.dto import PageDto, ProductDto
from backend.server.product.mapping import (
    additional_work_to_dto,
    binding_to_dto,
    page_specification_to_dto,
)

__all__ = [
    "order_to_dto",
    "report_to_dto",
]


def _money_to_str(value: Money) -> str:
    """Handles money to str.

    :param value: the value.

    :return: the str result.
    """
    return format(value.amount, "f")


def _operation_dtos_from_run(
        run: PrintRun,
) -> tuple[PrintOpDto, LaminateOpDto | None, DieCutOpDto | None, CutOpDto | None]:
    """Builds operation DTO fields from a stored print run.

    :param run: the run.

    :raises InvalidInput: if the run has no print operation on the wire.

    :return: print, laminate, die_cut, and cut DTOs.
    """
    printing: Print | None = None
    laminate: Laminate | None = None
    die_cut: DieCut | None = None
    cut: Cut | None = None
    for operation in run.operations:
        if isinstance(operation, Print):
            printing = operation
        elif isinstance(operation, Laminate):
            laminate = operation
        elif isinstance(operation, DieCut):
            die_cut = operation
        elif isinstance(operation, Cut):
            cut = operation
    if printing is None:
        raise InvalidInput(subject="print_run", reason="нет печати")
    laminate_dto = laminate_to_dto(laminate) if laminate is not None else None
    die_cut_dto = die_cut_to_dto(die_cut) if die_cut is not None else None
    cut_dto = cut_to_dto(cut) if cut is not None else None
    return (
        print_to_dto(printing),
        laminate_dto,
        die_cut_dto,
        cut_dto,
    )


def _page_to_dto(
        specification: PageSpecification,
        count: int,
        run: PrintRun,
        sheets: SheetRepository,
) -> PageDto:
    """Serializes one product page from its specification and print run.

    :param specification: the specification.
    :param count: how many of this page are in one product.
    :param run: assembled print run for this page.

    :return: the PageDto result.
    """
    print_dto, laminate_dto, die_cut_dto, cut_dto = _operation_dtos_from_run(run)
    press_sheet = sheets.take(run.imposition.press_sheet)
    return PageDto(
        specification=page_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(press_sheet),
        print=print_dto,
        laminate=laminate_dto,
        die_cut=die_cut_dto,
        cut=cut_dto,
    )


def order_to_dto(order: Order, sheets: SheetRepository) -> OrderDto:
    """Serializes a stored order.

    :param order: the order.
    :param sheets: catalog used to embed press sheets in page blocks.

    :return: the OrderDto result.
    """
    binding_dto = (
        None
        if order.product.binding is None
        else binding_to_dto(order.product.binding)
    )
    return OrderDto(
        id=order.id.value,
        count=order.count,
        description=order.description,
        created_at=order.created_at,
        product=ProductDto(
            parts_markup=order.product.parts_markup.value,
            binding_markup=order.product.binding_markup.value,
            blocks=tuple(
                _page_to_dto(spec, count, run, sheets)
                for (spec, count), run in zip(
                    order.product.pages.items(),
                    order.print_runs,
                    strict=True,
                )
            ),
            operations=tuple(
                additional_work_to_dto(op) for op in order.product.operations
            ),
            binding=binding_dto,
        ),
    )


def report_to_dto(report: OrderPriceReport) -> OrderReportDto:
    """Serializes an order price report.

    :param report: the report.

    :return: the OrderReportDto result.
    """
    return OrderReportDto(
        product_price=_money_to_str(report.product_price),
        order_price=_money_to_str(report.order_price),
        income=_money_to_str(report.income),
        impositions=report.impositions,
    )