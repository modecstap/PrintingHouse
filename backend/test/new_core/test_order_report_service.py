"""Behavior of order report use case."""

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.new_core.materials.film import LaminateKind
from backend.new_core.materials.spring import BobbinSpring, SpringFactory, SpringKind
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.product import BindingSide, Product, SpiralBinding
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.repository import OrderNotFound
from backend.new_core.order import OrderService
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import (
    InMemoryFilmRepository,
    InMemoryOrderRepository,
    InMemorySheetRepository,
    InMemorySpringRepository,
)
from backend.test.new_core.test_print_run import (
    _RunPricingFixtures,
    attach_die_cut_operator,
    build_run_without_block_operations,
    build_worked_run,
    chroma_zero_zero,
    binding_estimate_factory,
    order_service,
    page_operations_from_run,
    tax_scaling_order,
)
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, product_from_run


__all__ = [
    "test_order_report_scales_the_product_by_tax_and_the_order_count",
    "test_order_report_prices_die_cut_through_order_service",
    "test_order_report_keeps_stored_sheet_price_after_catalog_replace",
    "test_order_report_reflects_catalog_film_replace_after_save",
    "test_order_report_reflects_catalog_spring_replace_after_save",
    "test_order_report_raises_when_order_is_missing",
]

def _service_from_fixtures(run: object, ctx: _RunPricingFixtures) -> OrderService:
    """Handles service from fixtures.

    :param run: the run.
    :param ctx: shared test fixtures.

    :return: the OrderService result.
    """
    return order_service(InMemoryOrderRepository(), ctx)


def test_order_report_scales_the_product_by_tax_and_the_order_count():
    """Work of 100 with 10 percent markup is 110.

    Then times 100/93, then times 4.

    The run has no operations, so its block report is zero. Income is only
    the grossed-up markup times the order count because work is in cost price.
    """
    run, _, _, _, ctx, spec = build_run_without_block_operations()
    order = tax_scaling_order(run, spec)

    orders = InMemoryOrderRepository(orders={order.id: order})
    service = order_service(
        orders,
        ctx,
    )

    report = service.order_report(order.id)

    assert report.product_price == Money(Decimal("118.28"))
    assert report.order_price == Money(Decimal("473.12"))
    assert report.income == Money(Decimal("43.00"))
    assert report.impositions == (6,)


def test_order_report_prices_die_cut_through_order_service():
    """OrderService builds a DieCut estimate when pricing a stored run."""
    run, _, _, _, ctx, spec = build_run_without_block_operations()
    attach_die_cut_operator(run, ctx)
    order = Order(
        id=OrderID(5),
        product=Product(
            parts_markup=Percent(0),
        binding_markup=Percent(0),
            pages={spec: 1},
            operations=()),
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(run,),
        next_print_run_id=1,
    )
    service = order_service(
        InMemoryOrderRepository(orders={order.id: order}),
        ctx,
    )

    plain = build_run_without_block_operations()
    plain_run = plain[0]
    plain_spec = plain[5]
    plain_product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={plain_spec: 1},
        operations=(),
    )
    plain_order = Order(
        id=OrderID(6),
        product=plain_product,
        count=1,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(plain_run,),
        next_print_run_id=1,
    )
    plain_report = order_service(
        InMemoryOrderRepository(orders={plain_order.id: plain_order}),
        plain[4]).order_report(
        plain_order.id)

    report = service.order_report(order.id)
    assert report.order_price.amount > plain_report.order_price.amount


def test_order_report_keeps_stored_sheet_price_after_catalog_replace():
    """Report reloads the sheet from the catalog for pricing after save."""
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False)
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    service = order_service(InMemoryOrderRepository(), ctx, sheets=sheets)
    prepared = product_from_run(run, spec, operations=())
    order_id = service.save(prepared.product, prepared.productions, count=1)
    stored = service.get_order(order_id)
    operation_times = dict(stored.print_runs[0].operations)
    sheet_id = stored.print_runs[0].imposition.press_sheet
    before = service.order_report(order_id)
    sheet = sheets.take(run.imposition.press_sheet)
    sheet.replace(
        replace(sheet.paper, price_per_kilo=Money(Decimal(50_000))),
        sheet.format,
    )
    sheets.replace(sheet)
    after = service.order_report(order_id)
    assert after.order_price.amount > before.order_price.amount
    assert after.impositions == before.impositions
    unchanged = service.get_order(order_id)
    assert unchanged.print_runs[0].imposition.press_sheet == sheet_id
    assert dict(unchanged.print_runs[0].operations) == operation_times


def test_order_report_reflects_catalog_film_replace_after_save():
    """After PUT on the film catalog, report uses the new film price."""
    run, _, _, _, ctx, spec = build_worked_run(
        press_price=0,
        printer_startup=0,
        chroma=chroma_zero_zero(),
        with_cut=False,
    )
    films = InMemoryFilmRepository(items=dict(ctx.films))
    service = order_service(InMemoryOrderRepository(), ctx, films=films)
    prepared = product_from_run(run, spec, operations=())
    order_id = service.save(prepared.product, prepared.productions, count=1)
    before = service.order_report(order_id)
    film_id = spec.film_id
    assert film_id is not None
    film = films.take(film_id)
    film.replace(
        film.name,
        Money(Decimal(500)),
        film.density,
        film.coating,
        LaminateKind.ROLL,
    )
    films.replace(film)
    after = service.order_report(order_id)
    assert after.order_price.amount > before.order_price.amount


def test_order_report_reflects_catalog_spring_replace_after_save():
    """After replace on the spring catalog, report uses the new bobbin price."""
    run, _, _, _, ctx, spec = build_run_without_block_operations(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
    )
    springs = InMemorySpringRepository()
    spring = SpringFactory(springs).new(
        "бабина",
        Money(Decimal(100)),
        SpringKind.BOBBIN,
        None,
        9,
    )
    springs.save(spring)
    spring_id = spring.id
    service = order_service(
        InMemoryOrderRepository(),
        ctx,
        springs=springs,
        binding_factory=binding_estimate_factory(springs=springs),
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: 1},
        operations=(),
        binding=SpiralBinding(
            side=BindingSide.LONG,
            spring_id=spring_id,
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=1,
        ),
    )
    order_id = service.save(
        product,
        {spec: page_operations_from_run(run)},
        count=1,
    )
    before = service.order_report(order_id)
    bobbin = springs.take(spring_id)
    assert isinstance(bobbin, BobbinSpring)
    bobbin.replace(
        bobbin.name,
        Money(Decimal(500)),
        SpringKind.BOBBIN,
        None,
        bobbin.diameter,
    )
    springs.replace(bobbin)
    after = service.order_report(order_id)
    assert after.order_price.amount > before.order_price.amount


def test_order_report_raises_when_order_is_missing():
    """An unknown order id raises OrderNotFound from the order repository."""
    run, _, _, _, ctx, spec = build_run_without_block_operations()
    service = _service_from_fixtures(run, ctx)

    with pytest.raises(OrderNotFound):
        service.order_report(OrderID(999))
