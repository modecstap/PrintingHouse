"""Shared fixtures and builders for print-run pricing tests."""

from dataclasses import dataclass, field, replace

import pytest
from decimal import Decimal

from backend.new_core.order import OrderService
from backend.new_core.order.print_run import PrintRunFactory, PrintRunRecord
from backend.new_core.pricing import (
    BindingEstimateFactory,
    OrderPricing,
    PricingStrategyFactory,
    RunEstimate,
)
from backend.new_core.errors import InvalidInput
from backend.new_core.order.factory import OrderFactory
from backend.new_core.equipment.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterOperatorRepository,
    InMemoryCutterRepository,
    InMemoryDieCutterOperatorRepository,
    InMemoryFilmRepository,
    InMemoryGlueBinderRepository,
    InMemoryGlueOperatorRepository,
    InMemoryGlueRepository,
    InMemoryLaminatorOperatorRepository,
    InMemoryLaminatorRepository,
    InMemoryOrderRepository,
    InMemoryPressOperatorRepository,
    InMemoryPrinterRepository,
    InMemoryReferenceRepository,
    InMemorySpiralBinderRepository,
    InMemorySpiralOperatorRepository,
    InMemorySpringRepository,
    InMemoryStapleBinderRepository,
    InMemoryStapleOperatorRepository,
    InMemoryStapleRepository,
    InMemorySheetRepository,
)
from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.coating import Coating
from backend.new_core.materials.film import Film, FilmID, LaminateKind, RollFilm
from backend.new_core.materials.film import FilmDensity
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.order.order import Order, OrderID
from backend.new_core.imposition import Imposition, Spread
from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.values.money import Money
from backend.new_core.product import Lamination
from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.format import Format
from backend.new_core.materials import Paper, PaperDensity, PaperType
from backend.new_core.operations import PageOperations
from backend.new_core.operations.cut import Cut
from backend.new_core.operations.die_cut import DieCut
from backend.new_core.operations.laminate import Laminate
from backend.new_core.operations.print import Print
from backend.new_core.product import PageSpecification, Product
from backend.new_core.values import Percent
from backend.test.storage.helpers import (
    TEST_ORDER_CREATED_AT,
    assembly_additional_work,
    content_from_run,
    make_order,
    product_from_run,
)


from backend.test.storage.helpers import page_operations_from_run

__all__ = [
    "page_operations_from_run",
    "pricing_strategy_factory",
    "order_service",
    "build_worked_run",
    "build_run_without_block_operations",
    "build_run_with_free_chroma_pricing",
    "tax_scaling_order",
    "attach_die_cut_operator",
    "chroma_fill",
    "chroma_zero_zero",
    "chroma_one_zero",
    "chroma_one_one",
    "chroma_four_zero",
    "chroma_four_one",
    "chroma_four_four",
]


def chroma_fill(
    name: str,
    cyan: int,
    magenta: int,
    yellow: int,
    black: int,
) -> Chroma:
    """Builds one ``Chroma`` preset for pricing tests."""
    return Chroma(
        name=name,
        cyan=Percent(cyan),
        magenta=Percent(magenta),
        yellow=Percent(yellow),
        black=Percent(black),
    )


def chroma_zero_zero() -> Chroma:
    """0+0 — no ink, no press salary."""
    return chroma_fill("0+0", 0, 0, 0, 0)


def chroma_one_zero() -> Chroma:
    """1+0 — black only."""
    return chroma_fill("1+0", 0, 0, 0, 100)


def chroma_one_one() -> Chroma:
    """1+1 — double black."""
    return chroma_fill("1+1", 0, 0, 0, 200)


def chroma_four_zero() -> Chroma:
    """4+0 — full CMYK once each."""
    return chroma_fill("4+0", 100, 100, 100, 100)


def chroma_four_one() -> Chroma:
    """4+1 — full CMYK with double black."""
    return chroma_fill("4+1", 100, 100, 100, 200)


def chroma_four_four() -> Chroma:
    """4+4 — double CMYK."""
    return chroma_fill("4+4", 200, 200, 200, 200)


_DEFAULT_CHROMA = chroma_four_zero()


@dataclass
class _RunPricingFixtures:  # pylint: disable=too-many-instance-attributes
    """Equipment and staff looked up by id when building test run estimates.

    Nine independent in-memory catalogs; nesting them would only rename access.
    """
    printers: dict[PrinterID, Printer] = field(default_factory=dict)
    press_operators: dict[PressOperatorID, PressOperator] = field(
        default_factory=dict,
    )
    laminators: dict[LaminatorID, Laminator] = field(default_factory=dict)
    laminator_operators: dict[LaminatorOperatorID, LaminatorOperator] = field(
        default_factory=dict,
    )
    cutter_operators: dict[CutterOperatorID, CutterOperator] = field(
        default_factory=dict,
    )
    die_cut_operators: dict[DieCutterOperatorID, DieCutterOperator] = field(
        default_factory=dict,
    )
    cutters: dict[CutterID, Cutter] = field(default_factory=dict)
    sheets: dict[SheetID, Sheet] = field(default_factory=dict)
    films: dict[FilmID, Film] = field(default_factory=dict)


@dataclass
class _WorkedRunCatalog:
    """Catalog rows used when assembling a worked run."""

    printer: Printer
    press_operator: PressOperator
    laminator: Laminator
    laminator_operator: LaminatorOperator
    cutter: Cutter
    cutter_operator: CutterOperator
    press_sheet: Sheet
    film: Film
    resolved_film_id: FilmID


def pricing_strategy_factory(
    ctx: _RunPricingFixtures,
    *,
    printers: InMemoryPrinterRepository | None = None,
    films: InMemoryFilmRepository | None = None,
    sheets: InMemorySheetRepository | None = None,
) -> PricingStrategyFactory:
    """In-memory catalogs for pricing strategy tests.

    :param ctx: shared test fixtures.
    :param printers: the printers.
    :param films: the films.
    :param sheets: the press sheet catalog.

    :return: the PricingStrategyFactory result.
    """
    printer_repo = printers or InMemoryPrinterRepository(
        items=dict(ctx.printers))
    film_repo = films or InMemoryFilmRepository(items=dict(ctx.films))
    sheet_repo = sheets or InMemorySheetRepository(items=dict(ctx.sheets))
    return PricingStrategyFactory(
        printer_repo,
        InMemoryPressOperatorRepository(items=dict(ctx.press_operators)),
        InMemoryLaminatorRepository(items=dict(ctx.laminators)),
        InMemoryLaminatorOperatorRepository(
            items=dict(ctx.laminator_operators)),
        InMemoryCutterRepository(items=dict(ctx.cutters)),
        InMemoryCutterOperatorRepository(items=dict(ctx.cutter_operators)),
        InMemoryDieCutterOperatorRepository(items=dict(ctx.die_cut_operators)),
        film_repo,
        sheet_repo,
    )


def binding_estimate_factory(  # pylint: disable=too-many-arguments,too-many-locals
    *,
    springs: InMemorySpringRepository | None = None,
    staple_price: Money | None = None,
    staple_operator_salary: Money | None = None,
    staple_binder_startup: Money | None = None,
    glue_price: Money | None = None,
    glue_operator_salary: Money | None = None,
    glue_binder_startup: Money | None = None,
    spiral_operator_salary: Money | None = None,
    spiral_binder_startup: Money | None = None,
) -> BindingEstimateFactory:
    """In-memory binding factory with one zero-priced row per catalog at id 0."""
    zero = Money.zero()
    staples = InMemoryStapleRepository()
    staples.save(Staple(StapleID(0), "скоба", staple_price or zero))
    staple_operators = InMemoryStapleOperatorRepository()
    staple_operators.save(
        StapleOperator(StapleOperatorID(0), "оператор", staple_operator_salary or zero)
    )
    staple_binders = InMemoryStapleBinderRepository()
    staple_binders.save(
        StapleBinder(StapleBinderID(0), "станок", staple_binder_startup or zero)
    )
    glues = InMemoryGlueRepository()
    glues.save(Glue(GlueID(0), "клей", glue_price or zero))
    glue_operators = InMemoryGlueOperatorRepository()
    glue_operators.save(
        GlueOperator(GlueOperatorID(0), "оператор", glue_operator_salary or zero)
    )
    glue_binders = InMemoryGlueBinderRepository()
    glue_binders.save(
        GlueBinder(GlueBinderID(0), "станок", glue_binder_startup or zero)
    )
    spring_repo = springs or InMemorySpringRepository()
    spiral_operators = InMemorySpiralOperatorRepository()
    spiral_operators.save(
        SpiralOperator(
            SpiralOperatorID(0), "оператор", spiral_operator_salary or zero
        )
    )
    spiral_binders = InMemorySpiralBinderRepository()
    spiral_binders.save(
        SpiralBinder(SpiralBinderID(0), "станок", spiral_binder_startup or zero)
    )
    return BindingEstimateFactory(
        staples,
        staple_operators,
        staple_binders,
        glues,
        glue_operators,
        glue_binders,
        spring_repo,
        spiral_operators,
        spiral_binders,
    )


def print_run_factory(ctx: _RunPricingFixtures) -> PrintRunFactory:
    """Print run factory with catalogs seeded from worked-run fixtures."""
    return PrintRunFactory(
        InMemoryCutterRepository(items=dict(ctx.cutters)),
        InMemoryFilmRepository(items=dict(ctx.films)),
        InMemoryLaminatorRepository(items=dict(ctx.laminators)),
        InMemorySheetRepository(items=dict(ctx.sheets)),
    )


def order_service(
    orders: InMemoryOrderRepository,
    ctx: _RunPricingFixtures,
    *,
    films: InMemoryFilmRepository | None = None,
    sheets: InMemorySheetRepository | None = None,
    springs: InMemorySpringRepository | None = None,
    references: InMemoryReferenceRepository | None = None,
    binding_factory: BindingEstimateFactory | None = None,
) -> OrderService:
    """OrderService wired like production with in-memory catalogs.

    :param orders: the orders.
    :param ctx: shared test fixtures.
    :param films: the films.
    :param sheets: the press sheet catalog.
    :param springs: the spring catalog.
    :param references: the reference catalog.

    :return: the OrderService result.
    """
    film_repo = films or InMemoryFilmRepository(items=dict(ctx.films))
    sheet_repo = sheets or InMemorySheetRepository(items=dict(ctx.sheets))
    run_factory = PrintRunFactory(
        InMemoryCutterRepository(items=dict(ctx.cutters)),
        film_repo,
        InMemoryLaminatorRepository(items=dict(ctx.laminators)),
        sheet_repo,
    )
    return OrderService(
        orders,
        OrderFactory(orders, run_factory),
        OrderPricing(
            pricing_strategy_factory(ctx, films=films, sheets=sheets),
            binding_factory
            or binding_estimate_factory(
                springs=springs or InMemorySpringRepository()
            ),
        ),
        references or InMemoryReferenceRepository(),
    )


def _worked_run_catalog(  # pylint: disable=too-many-arguments
    *,
    printer_startup: int,
    press_salary: int,
    max_stack: int,
    paper_thickness: Decimal,
    press_density: int,
    press_price: int,
    press_width: int,
    press_height: int,
    sheet_id: SheetID | None,
    film_id: FilmID | None,
) -> _WorkedRunCatalog:
    """Builds default catalog entities for :func:`build_worked_run`.

    :param printer_startup: the printer startup.
    :param press_salary: the press salary.
    :param max_stack: the max stack.
    :param paper_thickness: the paper thickness.
    :param press_density: the press density.
    :param press_price: the press price.
    :param press_width: the press width.
    :param press_height: the press height.
    :param sheet_id: id of the sheet.
    :param film_id: id of the film.

    :return: the _WorkedRunCatalog result.
    """
    printer = Printer(
        id=PrinterID(1),
        name="№ 1",
        prices=PrinterPrices(
            startup=Money(Decimal(printer_startup)),
            cyan=Money(Decimal(1)),
            magenta=Money(Decimal(1)),
            yellow=Money(Decimal(1)),
            black=Money(Decimal(1)),
        ),
    )
    press_operator = PressOperator(
        id=PressOperatorID(1),
        name="№ 1",
        salary_by_operation=Money(Decimal(press_salary)),
    )
    laminator = Laminator(
        id=LaminatorID(1),
        name="№ 1",
        startup=Money(Decimal(10)),
        kind=LaminateKind.ROLL,
    )
    laminator_operator = LaminatorOperator(
        id=LaminatorOperatorID(1),
        name="№ 1",
        salary_by_operation=Money(Decimal(4)),
    )
    resolved_sheet_id = sheet_id or SheetID(1)
    resolved_film_id = film_id or FilmID(1)
    film = RollFilm(
        id=resolved_film_id,
        name="film",
        price=Money(Decimal(3)),
        density=FilmDensity(77),
        coating=Coating("Матовая"),
    )
    cutter = Cutter(id=CutterID(1), name="№ 1", max_stack=max_stack)
    cutter_operator = CutterOperator(
        id=CutterOperatorID(1),
        name="№ 1",
        salary_by_operation=Money(Decimal(7)),
    )
    press_sheet = Sheet(
        id=resolved_sheet_id,
        paper=Paper(
            density=PaperDensity(press_density),
            thickness=paper_thickness,
            type=PaperType("press"),
            price_per_kilo=Money(Decimal(press_price)),
        ),
        format=Format(
            name="press",
            height=press_height,
            width=press_width,
        ),
    )
    return _WorkedRunCatalog(
        printer=printer,
        press_operator=press_operator,
        laminator=laminator,
        laminator_operator=laminator_operator,
        cutter=cutter,
        cutter_operator=cutter_operator,
        press_sheet=press_sheet,
        film=film,
        resolved_film_id=resolved_film_id,
    )


def _worked_run_block_operations(
    catalog: _WorkedRunCatalog,
    *,
    with_laminate: bool,
    with_cut: bool,
    lamination: Lamination,
) -> tuple[tuple[object, ...], Print, Laminate | None, Cut | None]:
    """Builds block operations for :func:`build_worked_run`.

    :param catalog: the catalog.
    :param with_laminate: the with laminate.
    :param with_cut: the with cut.
    :param lamination: the lamination.

    :return: the tuple[tuple[object, ...], Print, Laminate | None, Cut | None] result.
    """
    printing = Print(
        printer_id=catalog.printer.id,
        operator_id=catalog.press_operator.id,
        sheet=catalog.press_sheet.id,
    )
    run_operations: list = [printing]
    include_laminate = with_laminate and lamination is not Lamination.DONT
    laminate = None
    if include_laminate:
        laminate = Laminate(
            laminator_id=catalog.laminator.id,
            operator_id=catalog.laminator_operator.id,
            film=catalog.resolved_film_id,
        )
        run_operations.append(laminate)
    cut = None
    if with_cut:
        cut = Cut(
            cutter_id=catalog.cutter.id,
            operator_id=catalog.cutter_operator.id,
        )
        run_operations.append(cut)
    return tuple(run_operations), printing, laminate, cut


def build_worked_run(  # pylint: disable=too-many-arguments
    *,
    target_width: int = 100,
    target_height: int = 100,
    press_width: int = 200,
    press_height: int = 300,
    press_density: int = 100,
    press_price: int = 1000,
    page_needed: int = 10,
    chroma: Chroma = _DEFAULT_CHROMA,
    printer_startup: int = 22,
    press_salary: int = 5,
    lamination: Lamination = Lamination.ONE_ZERO,
    max_stack: int = 50,
    paper_thickness: Decimal = Decimal(1),
    with_laminate: bool = True,
    with_cut: bool = True,
    parts_markup: Percent = Percent(0),
    sheet_id: SheetID | None = None,
    film_id: FilmID | None = None,
) -> tuple[
    PrintRun,
    Print | None,
    Laminate | None,
    Cut | None,
    _RunPricingFixtures,
    PageSpecification,
]:
    """Assembles one run and the operations the flags allow.

    :param target_width: the target width.
    :param target_height: the target height.
    :param press_width: the press width.
    :param press_height: the press height.
    :param press_density: the press density.
    :param press_price: the press price.
    :param page_needed: how many finished pages the run must yield.
    :param chroma: the chroma.
    :param printer_startup: the printer startup.
    :param press_salary: the press salary.
    :param lamination: the lamination.
    :param max_stack: the max stack.
    :param paper_thickness: the paper thickness.
    :param with_laminate: the with laminate.
    :param with_cut: the with cut.
    :param parts_markup: the parts markup.
    :param sheet_id: id of the sheet.
    :param film_id: id of the film.

    :return: run, operations, fixtures, and the matching page specification.
    """
    catalog = _worked_run_catalog(
        printer_startup=printer_startup,
        press_salary=press_salary,
        max_stack=max_stack,
        paper_thickness=paper_thickness,
        press_density=press_density,
        press_price=press_price,
        press_width=press_width,
        press_height=press_height,
        sheet_id=sheet_id,
        film_id=film_id,
    )
    target = Format(
        name="target",
        height=target_height,
        width=target_width,
    )
    edges = Edges(name="нет", bleeds=0, spacing=0)
    include_laminate = with_laminate and lamination is not Lamination.DONT
    specification = PageSpecification(
        target=target,
        paper_type=catalog.press_sheet.paper.type,
        paper_density=catalog.press_sheet.paper.density,
        chroma=chroma,
        lamination=lamination if include_laminate else Lamination.DONT,
        film_id=catalog.resolved_film_id if include_laminate else None,
        die_cut=False,
        edges=edges,
    )
    run_operations, printing, laminate, cut = _worked_run_block_operations(
        catalog,
        with_laminate=with_laminate,
        with_cut=with_cut,
        lamination=lamination,
    )
    imposition = Imposition(
        spread=Spread.from_format(target, 1),
        press_sheet=catalog.press_sheet.id,
        edges=edges,
    )
    page_ops = PageOperations(
        press_sheet=catalog.press_sheet.id,
        print=printing,
        laminate=laminate,
        die_cut=None,
        cut=cut,
    )
    sheet = catalog.press_sheet
    ctx = _RunPricingFixtures(
        printers={catalog.printer.id: catalog.printer},
        press_operators={catalog.press_operator.id: catalog.press_operator},
        laminators={catalog.laminator.id: catalog.laminator},
        laminator_operators={
            catalog.laminator_operator.id: catalog.laminator_operator,
        },
        cutter_operators={catalog.cutter_operator.id: catalog.cutter_operator},
        cutters={catalog.cutter.id: catalog.cutter},
        sheets={sheet.id: sheet},
        films={catalog.film.id: catalog.film},
    )
    run = print_run_factory(ctx).create_from_page_operations(
        PrintRunID(1),
        imposition,
        page_needed,
        specification,
        page_ops,
    )
    return run, printing, laminate, cut, ctx, specification


def build_run_without_block_operations(
    **kwargs,
) -> tuple[
    PrintRun,
    Print | None,
    Laminate | None,
    Cut | None,
    _RunPricingFixtures,
    PageSpecification,
]:
    """Worked run with one zero-price print and no laminate or cut.

    :param kwargs: the kwargs.

    :return: the tuple[PrintRun, Print | None, Laminate | None, Cut | None, _RunPricingFixtures] result.
    """
    return build_worked_run(
        with_laminate=False,
        with_cut=False,
        press_price=0,
        printer_startup=0,
        chroma=chroma_zero_zero(),
        **kwargs,
    )


def build_run_with_free_chroma_pricing(*,
                                       chroma: Chroma | None = None,
                                       page_needed: int | None = None,
                                       ) -> tuple[PrintRun,
                                                  Print | None,
                                                  Laminate | None,
                                                  Cut | None,
                                                  _RunPricingFixtures]:
    """Worked run with zero paper, startup, and press salary.

    :param chroma: the chroma.
    :param page_needed: how many finished pages the run must yield.

    :return: the tuple[PrintRun, Print | None, Laminate | None, Cut | None, _RunPricingFixtures] result.
    """
    kwargs: dict = {
        "press_price": 0,
        "printer_startup": 0,
        "press_salary": 0,
        "with_laminate": False,
        "with_cut": False,
    }
    if chroma is not None:
        kwargs["chroma"] = chroma
    if page_needed is not None:
        kwargs["page_needed"] = page_needed
    return build_worked_run(**kwargs)


def tax_scaling_order(
        run: PrintRun,
        specification: PageSpecification,
) -> Order:
    """Order with сборка work priced for tax and count scaling tests.

    :param run: the run.
    :param specification: product page matched to the run.

    :return: the Order result.
    """
    order = Order(
        id=OrderID(1),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={specification: 3},
            operations=(
                assembly_additional_work(
                    price=Decimal(100),
                    markup=Percent(10),
                ),
            ),
        ),
        count=4,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(run,),
        next_print_run_id=1,
    )
    return order


def attach_die_cut_operator(
    run: PrintRun,
    ctx: _RunPricingFixtures,
    *,
    operator_id: int = 2,
    salary: Decimal = Decimal(8),
) -> DieCutterOperator:
    """Appends a die-cut operation and registers the operator on ``ctx``.

    :param run: the run.
    :param ctx: shared test fixtures.
    :param operator_id: id of the operator.
    :param salary: the salary.

    :return: the DieCutterOperator result.
    """
    die_operator = DieCutterOperator(
        id=DieCutterOperatorID(operator_id),
        name=f"№ {operator_id}",
        salary_by_operation=Money(salary),
    )
    sheet = ctx.sheets[run.imposition.press_sheet]
    run.die_cut(DieCut(operator_id=die_operator.id), sheet=sheet)
    ctx.die_cut_operators[die_operator.id] = die_operator
    return die_operator


def _estimate(
    run: PrintRun,
    ctx: _RunPricingFixtures,
    *,
    parts_markup: Percent = Percent(0),
) -> RunEstimate:
    """Handles estimate.

    :param run: the run.
    :param ctx: shared test fixtures.
    :param parts_markup: the parts markup.

    :return: the RunEstimate result.
    """
    strategies = [
        pricing_strategy_factory(ctx).create(operation, run)
        for operation in run.operations
    ]
    sheet = ctx.sheets[run.imposition.press_sheet]
    return RunEstimate.create(
        strategies,
        run=run,
        press_sheet=sheet,
        parts_markup=parts_markup,
    )


def test_print_run_allows_empty_operations():
    """A run may have no operations until methods are called."""
    run, _, _, _, _, _ = build_worked_run(with_cut=False)
    fresh = PrintRun(
        run.id,
        run.imposition,
        run.page_needed,
        page_target=run.page_target,
    )
    assert fresh.operations == {}


def test_print_run_rejects_second_print():
    """A second print raises."""
    run, printing, _, _, ctx, spec = build_run_without_block_operations()
    sheet = ctx.sheets[run.imposition.press_sheet]
    with pytest.raises(InvalidInput, match="печать уже добавлена"):
        run.print(printing, spec.chroma, sheet=sheet)


def test_print_run_rejects_print_with_foreign_sheet():
    """Print rejects a sheet that is not the imposition press sheet."""
    run, printing, _, _, ctx, spec = build_run_without_block_operations()
    sheet = ctx.sheets[run.imposition.press_sheet]
    foreign = replace(
        printing,
        sheet=SheetID(printing.sheet.value + 99),
    )
    with pytest.raises(InvalidInput, match="печатный лист не совпадает"):
        run.print(foreign, spec.chroma, sheet=sheet)


def _record_from_run(run: PrintRun) -> PrintRunRecord:
    return PrintRunRecord(
        id=run.id,
        imposition=run.imposition,
        page_needed=run.page_needed,
        page_target=run.page_target,
        operations=dict(run.operations),
        chroma=run.chroma,
        lamination=run.lamination,
    )


def _rehydrate_order(
    *,
    count: int,
    records: tuple[PrintRunRecord, ...],
    run: PrintRun,
    specification: PageSpecification,
) -> Order:
    prepared = product_from_run(run, specification)
    return OrderFactory.rehydrate(
        OrderID(1),
        prepared.product,
        count,
        "",
        TEST_ORDER_CREATED_AT,
        next_print_run_id=len(records),
        runs=records,
    )


def test_order_factory_rehydrate_valid_data_not_corrupt():
    run, _, _, _, _, spec = build_worked_run()
    record = _record_from_run(run)
    order = _rehydrate_order(count=5, records=(record,), run=run, specification=spec)
    assert not order.is_corrupt
    assert order.count == 5


def test_order_factory_rehydrate_count_below_one_is_corrupt():
    """Rehydrate does not allocate ids; preserves stored ids when corrupt."""
    run, _, _, _, _, spec = build_worked_run()
    record = _record_from_run(run)
    order = _rehydrate_order(count=0, records=(record,), run=run, specification=spec)
    assert order.id == OrderID(1)
    assert order.next_print_run_id == 1
    assert order.is_corrupt
    assert order.count == 0


def test_order_factory_rehydrate_print_without_chroma_is_corrupt():
    run, _, _, _, _, spec = build_worked_run()
    record = replace(_record_from_run(run), chroma=None)
    order = _rehydrate_order(count=5, records=(record,), run=run, specification=spec)
    assert order.is_corrupt


def test_order_factory_rehydrate_page_needed_zero_is_corrupt():
    run, _, _, _, _, spec = build_worked_run()
    record = replace(_record_from_run(run), page_needed=0)
    order = _rehydrate_order(count=5, records=(record,), run=run, specification=spec)
    assert order.is_corrupt


def test_order_equality_is_by_id_only():
    """Two orders with the same id compare equal regardless of count."""
    run, _, _, _, ctx, spec = build_worked_run()
    content = content_from_run(run, spec, count=2)
    first = make_order(9, content, sheets=ctx.sheets)
    second = Order(
        first.id,
        first.product,
        count=99,
        description="другой",
        created_at=first.created_at,
        print_runs=first.print_runs,
        next_print_run_id=first.next_print_run_id,
    )
    assert first == second
    other = make_order(10, content, sheets=ctx.sheets)
    assert first != other


def test_print_run_equality_is_by_id_only():
    """Two print runs with the same id compare equal regardless of page_needed."""
    run, _, _, _, _, spec = build_worked_run()
    twin = PrintRun(
        run.id,
        run.imposition,
        page_needed=run.page_needed + 100,
        page_target=run.page_target,
    )
    assert run == twin
    other = PrintRun(
        PrintRunID(run.id.value + 1),
        run.imposition,
        run.page_needed,
        page_target=run.page_target,
    )
    assert run != other


def test_order_aggregate_fields_are_read_only():
    """Order state cannot be mutated from outside."""
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(1, content_from_run(run, spec, count=1), sheets=ctx.sheets)
    with pytest.raises(AttributeError):
        order.id = OrderID(99)  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.description = "другой"  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.created_at = TEST_ORDER_CREATED_AT  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.product = order.product  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.count = 5  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.print_runs.append(order.print_runs[0])  # type: ignore[attr-defined]
    with pytest.raises(AttributeError):
        order.next_print_run_id = 0  # type: ignore[misc]


def test_print_run_state_fields_are_read_only():
    """Print run imposition and recorded state cannot be mutated from outside."""
    run, printing, _, _, _, _ = build_worked_run()
    with pytest.raises(AttributeError):
        run.imposition = run.imposition  # type: ignore[misc]
    with pytest.raises((AttributeError, TypeError)):
        run.operations[printing] = 99  # type: ignore[index]
    with pytest.raises(AttributeError):
        run.chroma = run.chroma  # type: ignore[misc]
    with pytest.raises(AttributeError):
        run.lamination = run.lamination  # type: ignore[misc]


def test_order_constructor_accepts_count_below_one():
    """Birth invariants are not enforced on the Order constructor."""
    run, _, _, _, _, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    order = Order(
        OrderID(0),
        prepared.product,
        count=0,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    assert order.count == 0


def test_print_run_constructor_accepts_invalid_page_needed():
    """Birth invariants are not enforced on the PrintRun constructor."""
    run, _, _, _, _, _ = build_worked_run()
    invalid = PrintRun(
        run.id,
        run.imposition,
        page_needed=-3,
        page_target=run.page_target,
    )
    assert invalid.page_needed == -3


def test_order_factory_new_rejects_count_below_one():
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    orders = InMemoryOrderRepository()
    factory = OrderFactory(orders, print_run_factory(ctx))
    with pytest.raises(InvalidInput, match="количество меньше 1"):
        factory.new(prepared.product, prepared.productions, count=0)


def test_order_factory_new_rejects_zero_press_sheets():
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    product = replace(prepared.product, pages={spec: 0})
    orders = InMemoryOrderRepository()
    factory = OrderFactory(orders, print_run_factory(ctx))
    with pytest.raises(InvalidInput, match="печатных листов 0"):
        factory.new(product, prepared.productions, count=1)


def test_order_replace_rejects_count_below_one():
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(3, content_from_run(run, spec, count=2), sheets=ctx.sheets)
    with pytest.raises(InvalidInput, match="количество меньше 1"):
        order.replace(
            order.product,
            0,
            order.description,
            order.print_runs,
            order.next_print_run_id,
        )


