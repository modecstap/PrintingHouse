"""Maps product DTOs to domain and back."""

from __future__ import annotations

from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.errors import InvalidInput
from backend.new_core.materials import PaperDensity
from backend.new_core.materials import PaperType
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import SheetID, SheetRepository
from backend.new_core.materials.glue import GlueID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.operations import PageOperations
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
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
from backend.new_core.values import Money, Percent
from backend.server.chroma.mapping import chroma_from_dto, chroma_to_dto
from backend.server.decimal_input import decimal_from_amount_str
from backend.server.edges.mapping import edges_from_dto, edges_to_dto
from backend.server.format.mapping import format_from_dto, format_to_dto
from backend.server.materials.sheet.mapping import sheet_from_read_dto, sheet_to_read_dto
from backend.server.operations.cut.mapping import cut_from_dto, cut_to_dto
from backend.server.operations.die_cut.mapping import die_cut_from_dto, die_cut_to_dto
from backend.server.operations.laminate.mapping import laminate_from_dto, laminate_to_dto
from backend.server.operations.print.mapping import print_from_dto, print_to_dto
from backend.server.product.dto import (
    AdditionalWorkDto,
    BindingDto,
    PageDto,
    PageSpecificationDto,
    ProductDto,
)

__all__ = [
    "product_from_dto",
    "product_to_dto",
    "page_specification_from_dto",
    "page_specification_to_dto",
    "binding_to_dto",
    "additional_work_to_dto",
    "additional_work_from_dto",
]


def _money_from_str(value: str) -> Money:
    return Money(decimal_from_amount_str(value))


def _money_to_str(value: Money) -> str:
    return format(value.amount, "f")


def page_specification_from_dto(dto: PageSpecificationDto) -> PageSpecification:
    """Builds domain page specification from JSON.

    :param dto: the dto.

    :return: the PageSpecification result.
    """
    film_id = FilmID(dto.film_id) if dto.film_id is not None else None
    return PageSpecification(
        target=format_from_dto(dto.target),
        paper_type=PaperType(dto.paper_type),
        paper_density=PaperDensity(dto.paper_density),
        chroma=chroma_from_dto(dto.chroma),
        lamination=Lamination[dto.lamination],
        film_id=film_id,
        die_cut=dto.die_cut,
        edges=edges_from_dto(dto.edges),
    )


def page_specification_to_dto(specification: PageSpecification) -> PageSpecificationDto:
    """Serializes domain page specification to JSON.

    :param specification: the specification.

    :return: the PageSpecificationDto result.
    """
    film_id = (
        specification.film_id.value if specification.film_id is not None else None
    )
    return PageSpecificationDto(
        target=format_to_dto(specification.target),
        paper_type=specification.paper_type.value,
        paper_density=specification.paper_density.value,
        chroma=chroma_to_dto(specification.chroma),
        lamination=specification.lamination.name,
        film_id=film_id,
        die_cut=specification.die_cut,
        edges=edges_to_dto(specification.edges),
    )


def _page_from_dto(
        dto: PageDto,
) -> tuple[PageSpecification, int, PageOperations]:
    """Builds one page specification, count, and page operations from JSON.

    Does not check that operations match the specification; assembly on
    ``OrderService`` performs that.

    :param dto: the dto.

    :return: the specification, count, and PageOperations.
    """
    specification = page_specification_from_dto(dto.specification)
    press_sheet_id = SheetID(dto.press_sheet.id)
    printing = print_from_dto(dto.print, press_sheet_id)
    laminate: Laminate | None = None
    if dto.laminate is not None:
        laminate = laminate_from_dto(dto.laminate, specification.film_id)
    die_cut: DieCut | None = None
    if dto.die_cut is not None:
        die_cut = die_cut_from_dto(dto.die_cut)
    cut: Cut | None = None
    if dto.cut is not None:
        cut = cut_from_dto(dto.cut)
    operations = PageOperations(
        press_sheet=press_sheet_id,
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


def binding_to_dto(binding: Binding) -> BindingDto:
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


def additional_work_from_dto(dto: AdditionalWorkDto) -> AdditionalWork:
    """Builds domain additional work from JSON.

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

    Does not check that operations match the specification; assembly on
    ``OrderService`` performs that.

    :param dto: the dto.

    :raises InvalidInput: if the product pages are invalid.

    :return: the product and the page operations, in block order.
    """
    blocks_data = [_page_from_dto(block) for block in dto.blocks]
    page_pairs = [(specification, count) for specification, count, _ in blocks_data]
    binding = None if dto.binding is None else _binding_from_dto(dto.binding)
    product = Product(
        parts_markup=Percent(dto.parts_markup),
        binding_markup=Percent(dto.binding_markup),
        pages=page_pairs,
        operations=tuple(
            additional_work_from_dto(op) for op in dto.operations
        ),
        binding=binding,
    )
    productions = {
        specification: operations
        for specification, _, operations in blocks_data
    }
    return product, productions


def _page_to_dto_from_operations(
    specification: PageSpecification,
    count: int,
    operations: PageOperations,
    sheets: SheetRepository,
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
    laminate_dto = (
        laminate_to_dto(operations.laminate) if operations.laminate is not None else None
    )
    die_cut_dto = (
        die_cut_to_dto(operations.die_cut) if operations.die_cut is not None else None
    )
    cut_dto = cut_to_dto(operations.cut) if operations.cut is not None else None
    press_sheet = sheets.take(operations.press_sheet)
    return PageDto(
        specification=page_specification_to_dto(specification),
        count=count,
        press_sheet=sheet_to_read_dto(press_sheet),
        print=print_to_dto(operations.print),
        laminate=laminate_dto,
        die_cut=die_cut_dto,
        cut=cut_dto,
    )


def additional_work_to_dto(work: AdditionalWork) -> AdditionalWorkDto:
    """Serializes domain additional work to JSON.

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
        sheets: SheetRepository,
) -> ProductDto:
    """Serializes a domain product to JSON.

    :param product: the product.
    :param productions: operations for each page specification.
    :param sheets: catalog used to embed press sheets in the response.

    :return: the ProductDto result.
    """
    binding_dto = (
        None if product.binding is None else binding_to_dto(product.binding)
    )
    return ProductDto(
        parts_markup=product.parts_markup.value,
        binding_markup=product.binding_markup.value,
        blocks=tuple(
            _page_to_dto_from_operations(
                spec,
                count,
                productions[spec],
                sheets,
            )
            for spec, count in product.pages.items()
        ),
        operations=tuple(
            additional_work_to_dto(op) for op in product.operations
        ),
        binding=binding_dto,
    )