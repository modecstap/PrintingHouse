"""Maps JSON DTOs to domain objects and back."""

from __future__ import annotations

from decimal import Decimal

from backend.new_core.pricing import OrderReport
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.operations.cut.cut import Cut
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.operations.laminate.laminate import Laminate
from backend.new_core.operations.print.print import Print
from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.glue import GlueID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.order.order import Order, OrderID
from backend.new_core.operations.page_operations import PageOperations
from backend.new_core.order.print_run.print_run import PrintRun
from backend.new_core.product import (
    AdditionalWork,
    Binding,
    BindingSide,
    GlueBinding,
    HardcoverBinding,
    Lamination,
    PageSpecification,
    Product,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.base_markup import BaseMarkups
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
    chroma_from_dto,
    chroma_to_dto,
    edges_from_dto,
    edges_to_dto,
    sheet_from_read_dto,
    sheet_to_read_dto,
)
from backend.server.schemas import (
    AdditionalWorkDto,
    BindingDto,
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
    BaseMarkupsDto,
    ReferenceDto,
)
from backend.server.decimal_input import decimal_from_amount_str


__all__ = [
    "product_from_dto",
    "product_to_dto",
    "order_to_dto",
    "report_to_dto",
    "reference_from_dto",
    "reference_to_dto",
    "base_markups_from_dto",
    "base_markups_to_dto",
]

def _money_from_str(value: str) -> Money:
    """Handles money from str.

    :param value: the value.

    :return: the Money result.
    """
    return Money(decimal_from_amount_str(value))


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
        chroma=chroma_from_dto(dto.chroma),
        lamination=Lamination[dto.lamination],
        film_id=film_id,
        die_cut=dto.die_cut,
        edges=edges_from_dto(dto.edges),
    )


def _page_from_dto(
        dto: PageDto,
) -> tuple[PageSpecification, int, PageOperations]:
    """Builds one page specification, count, and page operations from JSON.

    Does not check that operations match the specification; assembly on
    ``OrderService`` performs that.

    :param dto: the dto.

    :raises InvalidInput: if laminate is set but the specification has no film.

    :return: the specification, count, and PageOperations.
    """
    specification = _specification_from_dto(dto.specification)
    press_sheet = sheet_from_read_dto(dto.press_sheet)
    printing = Print(
        printer_id=PrinterID(dto.print.printer_id),
        operator_id=PressOperatorID(dto.print.operator_id),
        sheet=press_sheet,
    )
    laminate: Laminate | None = None
    if dto.laminate is not None:
        if specification.film_id is None:
            raise InvalidInput("print_run", "нет плёнки")
        laminate = Laminate(
            laminator_id=LaminatorID(dto.laminate.laminator_id),
            operator_id=LaminatorOperatorID(dto.laminate.operator_id),
            film=specification.film_id,
        )
    die_cut: DieCut | None = None
    if dto.die_cut is not None:
        die_cut = DieCut(operator_id=DieCutterOperatorID(dto.die_cut.operator_id))
    cut: Cut | None = None
    if dto.cut is not None:
        cut = Cut(
            cutter_id=CutterID(dto.cut.cutter_id),
            operator_id=CutterOperatorID(dto.cut.operator_id),
        )
    operations = PageOperations(
        press_sheet=press_sheet,
        print=printing,
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )
    return specification, dto.count, operations


def _binding_from_dto(dto: BindingDto) -> Binding:
    """Builds domain binding from JSON.

    :param dto: the dto.

    :return: the Binding result.
    """
    side = BindingSide[dto.side]
    if dto.type == "STAPLE":
        assert dto.staple_id is not None
        assert dto.staple_operator_id is not None
        assert dto.staple_binder_id is not None
        assert dto.staple_count is not None
        return StapleBinding(
            side=side,
            staple_id=StapleID(dto.staple_id),
            operator_id=StapleOperatorID(dto.staple_operator_id),
            binder_id=StapleBinderID(dto.staple_binder_id),
            staple_count=dto.staple_count,
        )
    if dto.type == "GLUE":
        assert dto.glue_id is not None
        assert dto.glue_operator_id is not None
        assert dto.glue_binder_id is not None
        return GlueBinding(
            side=side,
            glue_id=GlueID(dto.glue_id),
            operator_id=GlueOperatorID(dto.glue_operator_id),
            binder_id=GlueBinderID(dto.glue_binder_id),
        )
    if dto.type == "SPIRAL":
        assert dto.spring_id is not None
        assert dto.spiral_operator_id is not None
        assert dto.spiral_binder_id is not None
        assert dto.spring_count is not None
        return SpiralBinding(
            side=side,
            spring_id=SpringID(dto.spring_id),
            operator_id=SpiralOperatorID(dto.spiral_operator_id),
            binder_id=SpiralBinderID(dto.spiral_binder_id),
            spring_count=dto.spring_count,
        )
    assert dto.salary is not None
    return HardcoverBinding(
        side=side,
        salary=_money_from_str(dto.salary),
    )


def _binding_to_dto(binding: Binding) -> BindingDto:
    """Serializes domain binding to JSON.

    :param binding: the binding.

    :return: the BindingDto result.
    """
    if isinstance(binding, StapleBinding):
        return BindingDto(
            type="STAPLE",
            side=binding.side.name,
            staple_id=binding.staple_id.value,
            staple_operator_id=binding.operator_id.value,
            staple_binder_id=binding.binder_id.value,
            staple_count=binding.staple_count,
        )
    if isinstance(binding, GlueBinding):
        return BindingDto(
            type="GLUE",
            side=binding.side.name,
            glue_id=binding.glue_id.value,
            glue_operator_id=binding.operator_id.value,
            glue_binder_id=binding.binder_id.value,
        )
    if isinstance(binding, SpiralBinding):
        return BindingDto(
            type="SPIRAL",
            side=binding.side.name,
            spring_id=binding.spring_id.value,
            spiral_operator_id=binding.operator_id.value,
            spiral_binder_id=binding.binder_id.value,
            spring_count=binding.spring_count,
        )
    assert isinstance(binding, HardcoverBinding)
    return BindingDto(
        type="HARDCOVER",
        side=binding.side.name,
        salary=_money_to_str(binding.salary),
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
) -> tuple[Product, dict[PageSpecification, PageOperations]]:
    """Builds a domain product and the page operations of each block.

    :param dto: the dto.

    :raises InvalidInput: if two blocks share one page specification, or
        if a block has laminate without a film on the specification.
        Whether each operation bag fits its specification is checked when
        the order is assembled.

    :return: the product and the page operations, in block order.
    """
    pages: dict[PageSpecification, int] = {}
    productions: dict[PageSpecification, PageOperations] = {}
    for block in dto.blocks:
        specification, count, operations = _page_from_dto(block)
        if specification in pages:
            raise InvalidInput(
                subject="Product",
                reason="спецификация страницы повторяется",
            )
        pages[specification] = count
        productions[specification] = operations
    binding = None if dto.binding is None else _binding_from_dto(dto.binding)
    return Product(
        parts_markup=Percent(dto.parts_markup),
        binding_markup=Percent(dto.binding_markup),
        pages=pages,
        operations=tuple(
            _additional_work_from_dto(op) for op in dto.operations
        ),
        binding=binding,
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
        chroma=chroma_to_dto(specification.chroma),
        lamination=specification.lamination.name,
        film_id=film_id,
        die_cut=specification.die_cut,
        edges=edges_to_dto(specification.edges),
    )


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
    laminate_dto: LaminateOpDto | None = None
    if laminate is not None:
        laminate_dto = LaminateOpDto(
            laminator_id=laminate.laminator_id.value,
            operator_id=laminate.operator_id.value,
        )
    die_cut_dto: DieCutOpDto | None = None
    if die_cut is not None:
        die_cut_dto = DieCutOpDto(
            operator_id=die_cut.operator_id.value,
        )
    cut_dto: CutOpDto | None = None
    if cut is not None:
        cut_dto = CutOpDto(
            cutter_id=cut.cutter_id.value,
            operator_id=cut.operator_id.value,
        )
    return (
        PrintOpDto(
            printer_id=printing.printer_id.value,
            operator_id=printing.operator_id.value,
        ),
        laminate_dto,
        die_cut_dto,
        cut_dto,
    )


def _page_to_dto(
        specification: PageSpecification,
        count: int,
        run: PrintRun,
) -> PageDto:
    """Serializes one product page from its specification and print run.

    :param specification: the specification.
    :param count: how many of this page are in one product.
    :param run: assembled print run for this page.

    :return: the PageDto result.
    """
    print_dto, laminate_dto, die_cut_dto, cut_dto = _operation_dtos_from_run(run)
    return PageDto(
        specification=_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(run.imposition.press_sheet),
        print=print_dto,
        laminate=laminate_dto,
        die_cut=die_cut_dto,
        cut=cut_dto,
    )


def _page_to_dto_from_operations(
        specification: PageSpecification,
        count: int,
        operations: PageOperations,
) -> PageDto:
    """Serializes one product page from page operations without a stored run.

    :param specification: the specification.
    :param count: how many of this page are in one product.
    :param operations: equipment and materials for this page.

    :raises InvalidInput: if operations omit print on the wire.

    :return: the PageDto result.
    """
    if operations.print is None:
        raise InvalidInput(subject="print_run", reason="нет печати")
    laminate_dto: LaminateOpDto | None = None
    if operations.laminate is not None:
        laminate_dto = LaminateOpDto(
            laminator_id=operations.laminate.laminator_id.value,
            operator_id=operations.laminate.operator_id.value,
        )
    die_cut_dto: DieCutOpDto | None = None
    if operations.die_cut is not None:
        die_cut_dto = DieCutOpDto(
            operator_id=operations.die_cut.operator_id.value,
        )
    cut_dto: CutOpDto | None = None
    if operations.cut is not None:
        cut_dto = CutOpDto(
            cutter_id=operations.cut.cutter_id.value,
            operator_id=operations.cut.operator_id.value,
        )
    return PageDto(
        specification=_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(operations.press_sheet),
        print=PrintOpDto(
            printer_id=operations.print.printer_id.value,
            operator_id=operations.print.operator_id.value,
        ),
        laminate=laminate_dto,
        die_cut=die_cut_dto,
        cut=cut_dto,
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
        productions: dict[PageSpecification, PageOperations],
) -> ProductDto:
    """Serializes a domain product to JSON.

    :param product: the product.
    :param productions: operations for each page specification.

    :return: the ProductDto result.
    """
    binding_dto = (
        None if product.binding is None else _binding_to_dto(product.binding)
    )
    return ProductDto(
        parts_markup=product.parts_markup.value,
        binding_markup=product.binding_markup.value,
        blocks=tuple(
            _page_to_dto_from_operations(spec, count, productions[spec])
            for spec, count in product.pages.items()
        ),
        operations=tuple(
            _additional_work_to_dto(op) for op in product.operations
        ),
        binding=binding_dto,
    )


def order_to_dto(order: Order) -> OrderDto:
    """Serializes a stored order.

    :param order: the order.

    :return: the OrderDto result.
    """
    binding_dto = (
        None
        if order.product.binding is None
        else _binding_to_dto(order.product.binding)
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
                _page_to_dto(spec, count, run)
                for (spec, count), run in zip(
                    order.product.pages.items(),
                    order.print_runs,
                    strict=True,
                )
            ),
            operations=tuple(
                _additional_work_to_dto(op) for op in order.product.operations
            ),
            binding=binding_dto,
        ),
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


def base_markups_from_dto(dto: BaseMarkupsDto) -> BaseMarkups:
    """Builds domain base markups from JSON.

    :param dto: the dto.

    :return: the BaseMarkups result.
    """
    return BaseMarkups(
        parts=Percent(dto.parts_markup),
        binding=Percent(dto.binding_markup),
        additional_work=Percent(dto.additional_work_markup),
    )


def base_markups_to_dto(markups: BaseMarkups) -> BaseMarkupsDto:
    """Serializes company-wide default markups.

    :param markups: the markups.

    :return: the BaseMarkupsDto result.
    """
    return BaseMarkupsDto(
        parts_markup=markups.parts.value,
        binding_markup=markups.binding.value,
        additional_work_markup=markups.additional_work.value,
    )
