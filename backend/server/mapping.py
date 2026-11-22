"""Maps JSON DTOs to domain objects and back."""

from __future__ import annotations

from decimal import Decimal

from backend.new_core.accountant.order_report import OrderReport
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import Sheet
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.operations.print.print import Print
from backend.new_core.operations.run_operation import RunOperation
from backend.new_core.order.additional_work import AdditionalWork
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.product import Product
from backend.new_core.order.production import (
    ProductionSetup,
    checked_production,
)
from backend.new_core.page_specification import PageSpecification
from backend.new_core.reference.reference import Reference
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.server.catalog_mapping import (
    chroma_from_read_dto,
    chroma_to_read_dto,
    edges_from_read_dto,
    edges_to_read_dto,
    sheet_from_read_dto,
    sheet_to_read_dto,
)
from backend.server.schemas import (
    AdditionalWorkDto,
    CutOpDto,
    DieCutOpDto,
    FormatDto,
    LaminateOpDto,
    OrderDto,
    OrderReportDto,
    PageDto,
    PageSpecificationDto,
    PrintOpDto,
    ProductDto,
    ReferenceDto,
    RunOperationDto,
)


__all__ = [
    "product_from_dto",
    "product_to_dto",
    "order_to_dto",
    "report_to_dto",
    "reference_from_dto",
    "reference_to_dto",
]

def _money_from_str(value: str) -> Money:
    """Handles money from str.

    :param value: the value.

    :return: the Money result.
    """
    return Money(Decimal(value))


def _money_to_str(value: Money) -> str:
    """Handles money to str.

    :param value: the value.

    :return: the str result.
    """
    return format(value.amount, "f")


def _format_from_dto(dto: FormatDto) -> Format:
    """Handles format from dto.

    :param dto: the dto.

    :return: the Format result.
    """
    return Format(name=dto.name, height=dto.height, width=dto.width)


def _specification_from_dto(dto: PageSpecificationDto) -> PageSpecification:
    """Handles specification from dto.

    :param dto: the dto.

    :return: the PageSpecification result.
    """
    film_id = FilmID(dto.film_id) if dto.film_id is not None else None
    return PageSpecification(
        target=_format_from_dto(dto.target),
        paper_type=PaperType(dto.paper_type),
        paper_density=PaperDensity(dto.paper_density),
        chroma=chroma_from_read_dto(dto.chroma),
        lamination=Lamination[dto.lamination],
        film_id=film_id,
        die_cut=dto.die_cut,
        edges=edges_from_read_dto(dto.edges),
    )


def _operation_from_dto(
        dto: RunOperationDto,
        *,
        sheet: Sheet,
        film_id: FilmID | None,
) -> RunOperation | None:
    """Handles operation from dto.

    :param dto: the dto.

    :raises InvalidInput: if exactly one cut field is set.
    :raises TypeError: when the operation fails.

    :return: the RunOperation result, or None when both cut fields are empty.
    """
    if isinstance(dto, PrintOpDto):
        return Print(
            printer_id=PrinterID(dto.printer_id),
            operator_id=PressOperatorID(dto.operator_id),
            sheet=sheet,
        )
    if isinstance(dto, LaminateOpDto):
        if film_id is None:
            raise InvalidInput("ProductionSetup", "нет плёнки")
        return Laminate(
            laminator_id=LaminatorID(dto.laminator_id),
            operator_id=LaminatorOperatorID(dto.operator_id),
            film=film_id,
        )
    if isinstance(dto, CutOpDto):
        cutter_set = dto.cutter_id is not None
        operator_set = dto.operator_id is not None
        if cutter_set != operator_set:
            raise InvalidInput("ProductionSetup", "у резки задано только одно поле")
        if not cutter_set:
            return None
        assert dto.cutter_id is not None
        assert dto.operator_id is not None
        return Cut(
            cutter_id=CutterID(dto.cutter_id),
            operator_id=CutterOperatorID(dto.operator_id),
        )
    if isinstance(dto, DieCutOpDto):
        return DieCut(operator_id=DieCutterOperatorID(dto.operator_id))
    raise TypeError(f"unknown operation dto: {type(dto)!r}")


def _page_from_dto(
        dto: PageDto,
) -> tuple[PageSpecification, int, ProductionSetup]:
    """Builds one page specification, count, and production from JSON.

    :param dto: the dto.

    :return: the specification, count, and ProductionSetup.
    """
    specification = _specification_from_dto(dto.specification)
    press_sheet = sheet_from_read_dto(dto.press_sheet)
    operations = tuple(
        operation
        for operation in (
            _operation_from_dto(
                op,
                sheet=press_sheet,
                film_id=specification.film_id,
            )
            for op in dto.operations
        )
        if operation is not None
    )
    return (
        specification,
        dto.count,
        checked_production(specification, operations),
    )


def _additional_work_from_dto(dto: AdditionalWorkDto) -> AdditionalWork:
    """Handles additional work from dto.

    :param dto: the dto.

    :return: the AdditionalWork result.
    """
    return AdditionalWork(
        name=dto.name,
        price=_money_from_str(dto.price),
        description=dto.description,
        markup=Percent(dto.markup),
    )


def product_from_dto(
        dto: ProductDto,
) -> tuple[Product, dict[PageSpecification, ProductionSetup]]:
    """Builds a domain product and the production setup of each page.

    :param dto: the dto.

    :raises InvalidInput: if two blocks share one page specification.

    :return: the product and the setups, in block order.
    """
    pages: dict[PageSpecification, int] = {}
    productions: dict[PageSpecification, ProductionSetup] = {}
    for block in dto.blocks:
        specification, count, setup = _page_from_dto(block)
        if specification in pages:
            raise InvalidInput(
                subject="Product",
                reason="спецификация страницы повторяется",
            )
        pages[specification] = count
        productions[specification] = setup
    return Product(
        parts_markup=Percent(dto.parts_markup),
        pages=pages,
        operations=tuple(
            _additional_work_from_dto(op) for op in dto.operations
        ),
    ), productions


def _format_to_dto(fmt: Format) -> FormatDto:
    """Handles format to dto.

    :param fmt: the fmt.

    :return: the FormatDto result.
    """
    return FormatDto(name=fmt.name, height=fmt.height, width=fmt.width)


def _specification_to_dto(specification: PageSpecification) -> PageSpecificationDto:
    """Handles specification to dto.

    :param specification: the specification.

    :return: the PageSpecificationDto result.
    """
    film_id = (
        specification.film_id.value if specification.film_id is not None else None
    )
    return PageSpecificationDto(
        target=_format_to_dto(specification.target),
        paper_type=specification.paper_type.value,
        paper_density=specification.paper_density.value,
        chroma=chroma_to_read_dto(specification.chroma),
        lamination=specification.lamination.name,
        film_id=film_id,
        die_cut=specification.die_cut,
        edges=edges_to_read_dto(specification.edges),
    )


def _operation_to_dto(operation: RunOperation) -> RunOperationDto:
    """Handles operation to dto.

    :param operation: the operation.

    :raises TypeError: when the operation fails.

    :return: the RunOperationDto result.
    """
    if isinstance(operation, Print):
        return PrintOpDto(
            kind="print",
            printer_id=operation.printer_id.value,
            operator_id=operation.operator_id.value,
        )
    if isinstance(operation, Laminate):
        return LaminateOpDto(
            kind="laminate",
            laminator_id=operation.laminator_id.value,
            operator_id=operation.operator_id.value,
        )
    if isinstance(operation, Cut):
        return CutOpDto(
            kind="cut",
            cutter_id=operation.cutter_id.value,
            operator_id=operation.operator_id.value,
        )
    if isinstance(operation, DieCut):
        return DieCutOpDto(
            kind="die_cut",
            operator_id=operation.operator_id.value,
        )
    raise TypeError(f"unsupported operation: {type(operation)!r}")


def _page_to_dto(
        specification: PageSpecification,
        count: int,
        setup: ProductionSetup,
) -> PageDto:
    """Serializes one product page.

    :param specification: the specification.
    :param count: how many of this page are in one product.
    :param setup: the setup.

    :return: the PageDto result.
    """
    return PageDto(
        specification=_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(setup.print.sheet),
        operations=tuple(_operation_to_dto(op) for op in setup.operations()),
    )


def _additional_work_to_dto(work: AdditionalWork) -> AdditionalWorkDto:
    """Handles additional work to dto.

    :param work: the work.

    :return: the AdditionalWorkDto result.
    """
    return AdditionalWorkDto(
        name=work.name,
        price=_money_to_str(work.price),
        description=work.description,
        markup=work.markup.value,
    )


def product_to_dto(
        product: Product,
        productions: dict[PageSpecification, ProductionSetup],
) -> ProductDto:
    """Serializes a domain product to JSON.

    :param product: the product.
    :param productions: how each page specification is produced.

    :return: the ProductDto result.
    """
    return ProductDto(
        parts_markup=product.parts_markup.value,
        blocks=tuple(
            _page_to_dto(spec, count, productions[spec])
            for spec, count in product.pages.items()
        ),
        operations=tuple(
            _additional_work_to_dto(op) for op in product.operations
        ),
    )


def order_to_dto(order: Order) -> OrderDto:
    """Serializes a stored order.

    :param order: the order.

    :return: the OrderDto result.
    """
    return OrderDto(
        id=order.id.value,
        count=order.count,
        description=order.description,
        created_at=order.created_at,
        product=product_to_dto(order.product, order.productions),
    )


def report_to_dto(report: OrderReport) -> OrderReportDto:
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


def reference_from_dto(dto: ReferenceDto) -> Reference:
    """Builds a domain reference from JSON.

    :param dto: the dto.

    :return: the Reference result.
    """
    return Reference(
        name=dto.name,
        description=dto.description,
        order_id=OrderID(dto.order_id),
    )


def reference_to_dto(reference: Reference) -> ReferenceDto:
    """Serializes a reference row.

    :param reference: the reference.

    :return: the ReferenceDto result.
    """
    return ReferenceDto(
        name=reference.name,
        description=reference.description,
        order_id=reference.order_id.value,
    )
