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
from backend.new_core.order.order import Order, OrderID, page_productions
from backend.new_core.operations import ProductionSetup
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
    ReferenceDto,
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
        chroma=chroma_from_dto(dto.chroma),
        lamination=Lamination[dto.lamination],
        film_id=film_id,
        die_cut=dto.die_cut,
        edges=edges_from_dto(dto.edges),
    )


def _page_from_dto(
        dto: PageDto,
) -> tuple[PageSpecification, int, ProductionSetup]:
    """Builds one page specification, count, and production from JSON.

    Does not check that the setup matches the specification; use
    ``Order.produce`` for that.

    :param dto: the dto.

    :raises InvalidInput: if laminate is set but the specification has no film.

    :return: the specification, count, and ProductionSetup.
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
            raise InvalidInput("ProductionSetup", "нет плёнки")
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
    setup = ProductionSetup(
        print=printing,
        laminate=laminate,
        die_cut=die_cut,
        cut=cut,
    )
    return specification, dto.count, setup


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
        return SpiralBinding(
            side=side,
            spring_id=SpringID(dto.spring_id),
            operator_id=SpiralOperatorID(dto.spiral_operator_id),
            binder_id=SpiralBinderID(dto.spiral_binder_id),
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
) -> tuple[Product, dict[PageSpecification, ProductionSetup]]:
    """Builds a domain product and the production setup of each page.

    :param dto: the dto.

    :raises InvalidInput: if two blocks share one page specification, or
        if a block has laminate without a film on the specification.
        Whether each setup fits its specification is checked in
        ``Order.produce``.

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
    laminate_dto: LaminateOpDto | None = None
    if setup.laminate is not None:
        laminate_dto = LaminateOpDto(
            laminator_id=setup.laminate.laminator_id.value,
            operator_id=setup.laminate.operator_id.value,
        )
    die_cut_dto: DieCutOpDto | None = None
    if setup.die_cut is not None:
        die_cut_dto = DieCutOpDto(
            operator_id=setup.die_cut.operator_id.value,
        )
    cut_dto: CutOpDto | None = None
    if setup.cut is not None:
        cut_dto = CutOpDto(
            cutter_id=setup.cut.cutter_id.value,
            operator_id=setup.cut.operator_id.value,
        )
    return PageDto(
        specification=_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(setup.print.sheet),
        print=PrintOpDto(
            printer_id=setup.print.printer_id.value,
            operator_id=setup.print.operator_id.value,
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
        productions: dict[PageSpecification, ProductionSetup],
) -> ProductDto:
    """Serializes a domain product to JSON.

    :param product: the product.
    :param productions: how each page specification is produced.

    :return: the ProductDto result.
    """
    binding_dto = (
        None if product.binding is None else _binding_to_dto(product.binding)
    )
    return ProductDto(
        parts_markup=product.parts_markup.value,
        binding_markup=product.binding_markup.value,
        blocks=tuple(
            _page_to_dto(spec, count, productions[spec])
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
    return OrderDto(
        id=order.id.value,
        count=order.count,
        description=order.description,
        created_at=order.created_at,
        product=product_to_dto(order.product, page_productions(order)),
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
