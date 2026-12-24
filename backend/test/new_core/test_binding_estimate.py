"""Binding estimate value object and factory."""

from decimal import Decimal

import pytest

from backend.new_core.pricing import Accountant, CostReport
from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.format import Format
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.materials.staple import StapleID, StapleNotFound
from backend.new_core.order.order import Order, OrderID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.product import (
    BindingSide,
    Lamination,
    PageSpecification,
    Product,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.pricing import BindingEstimate
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository
from backend.test.new_core.test_print_run import (
    _estimate,
    binding_estimate_factory,
    build_run_without_block_operations,
)
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT


__all__ = [
    "test_binding_estimate_factory_returns_zero_without_binding",
    "test_binding_estimate_factory_prices_bobbin_on_longest_block",
    "test_binding_estimate_factory_scales_spiral_work_by_spring_count",
    "test_binding_estimate_factory_rejects_missing_staple",
    "test_binding_startup_divided_by_count",
    "test_order_cost_report_sums_binding_startup",
    "test_accountant_uses_binding_estimate_not_product_binding",
]


def _spec(width: int, height: int, *, chroma_id: int = 1) -> PageSpecification:
    return PageSpecification(
        target=Format(name="page", height=height, width=width),
        paper_type=PaperType("offset"),
        paper_density=PaperDensity(80),
        chroma=Chroma(
            name=f"0+0-{chroma_id}",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
        lamination=Lamination.DONT,
        film_id=None,
        die_cut=False,
        edges=Edges(name="", bleeds=0, spacing=0),
    )


def _product(pages: dict[PageSpecification, int], binding) -> Product:
    return Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages=pages,
        operations=(),
        binding=binding,
    )


def test_binding_estimate_factory_returns_zero_without_binding() -> None:
    """No binding yields a zero report without reading catalogs."""
    product = _product({_spec(148, 210): 1}, None)
    estimate = binding_estimate_factory().for_product(product, count=1)
    assert estimate.cost_report() == CostReport.zero()


def test_binding_estimate_factory_prices_bobbin_on_longest_block() -> None:
    """Two LONG blocks 148×210 and 210×297 yield material 29.70."""
    springs = InMemorySpringRepository()
    spring = SpringFactory(springs).create(
        "бабина",
        Money(Decimal(100)),
        SpringKind.BOBBIN,
        None,
        9,
    )
    springs.save(spring)
    spring_id = spring.id
    product = _product(
        {_spec(148, 210): 1, _spec(210, 297, chroma_id=2): 1},
        SpiralBinding(
            side=BindingSide.LONG,
            spring_id=spring_id,
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=1,
        ),
    )
    factory = binding_estimate_factory(springs=springs)
    report = factory.for_product(product, count=1).cost_report()
    assert report.material == Money(Decimal("29.70"))
    assert report.work == Money.zero()


def test_binding_estimate_factory_scales_spiral_work_by_spring_count() -> None:
    """spring_count=3 triples material and operator work; startup stays once per product."""
    springs = InMemorySpringRepository()
    spring = SpringFactory(springs).create(
        "бабина",
        Money(Decimal(100)),
        SpringKind.BOBBIN,
        None,
        9,
    )
    springs.save(spring)
    spring_id = spring.id
    product = _product(
        {_spec(148, 210): 1, _spec(210, 297, chroma_id=2): 1},
        SpiralBinding(
            side=BindingSide.LONG,
            spring_id=spring_id,
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=3,
        ),
    )
    factory = binding_estimate_factory(
        springs=springs,
        spiral_operator_salary=Money(Decimal("4")),
        spiral_binder_startup=Money(Decimal("10")),
    )
    report = factory.for_product(product, count=1).cost_report()
    assert report.material == Money(Decimal("89.10"))
    assert report.work == Money(Decimal("12"))
    assert report.startup == Money(Decimal("10"))


def test_binding_estimate_factory_rejects_missing_staple() -> None:
    """Unknown staple_id raises StapleNotFound."""
    product = _product(
        {_spec(148, 210): 1},
        StapleBinding(
            side=BindingSide.LONG,
            staple_id=StapleID(1),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=1,
        ),
    )
    with pytest.raises(StapleNotFound):
        binding_estimate_factory().for_product(product, count=1)


def test_binding_startup_divided_by_count() -> None:
    """Binder startup 10 at count 4 yields per-product startup 2.50."""
    product = _product(
        {_spec(148, 210): 1},
        StapleBinding(
            side=BindingSide.LONG,
            staple_id=StapleID(0),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=1,
        ),
    )
    factory = binding_estimate_factory(staple_binder_startup=Money(Decimal("10")))
    report = factory.for_product(product, count=4).cost_report()
    assert report.startup == Money(Decimal("2.50"))


def _zero_run_estimate():
    run, _, _, _, ctx, _ = build_run_without_block_operations()
    return _estimate(run, ctx)


def test_order_cost_report_sums_binding_startup() -> None:
    """Order cost report totals one machine startup when it divides evenly."""
    product = _product(
        {_spec(148, 210): 1},
        StapleBinding(
            side=BindingSide.LONG,
            staple_id=StapleID(0),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=1,
        ),
    )
    estimate = binding_estimate_factory(
        staple_binder_startup=Money(Decimal("10"))
    ).for_product(product, count=4)
    order = Order(
        id=OrderID(1),
        product=product,
        count=4,
        description="",
        created_at=TEST_ORDER_CREATED_AT,
        print_runs=(),
        next_print_run_id=0,
    )
    report = Accountant().order_cost_report(
        (_zero_run_estimate(),),
        order,
        binding_estimate=estimate,
    )
    assert report.startup == Money(Decimal("10.00"))


def test_accountant_uses_binding_estimate_not_product_binding() -> None:
    """The accountant adds the estimate slice, not binding fields on the product."""
    product = _product(
        {_spec(148, 210): 1},
        StapleBinding(
            side=BindingSide.LONG,
            staple_id=StapleID(0),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=1,
        ),
    )
    estimate = BindingEstimate.create(
        material=Money(Decimal("99")),
        work=Money(Decimal("1")),
        startup=Money.zero(),
    )
    report = Accountant().product_cost_report(
        product,
        (_zero_run_estimate(),),
        binding_estimate=estimate,
    )
    assert report.material == Money(Decimal("99"))
    assert report.work == Money(Decimal("1"))