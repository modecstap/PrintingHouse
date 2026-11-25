"""Binding estimate value object and factory."""

from decimal import Decimal

import pytest

from backend.new_core.accountant.accountant import Accountant
from backend.new_core.accountant.cost_report import CostReport
from backend.new_core.chroma import Chroma, ChromaID
from backend.new_core.edges import Edges, EdgesID
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.materials.spring_repository import SpringNotFound
from backend.new_core.operations.laminate.lamination import Lamination
from backend.new_core.order.binding import (
    BindingSide,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.order.binding_estimate import BindingEstimate
from backend.new_core.order.binding_estimate_factory import BindingEstimateFactory
from backend.new_core.order.product import Product
from backend.new_core.page_specification import PageSpecification
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository


__all__ = [
    "test_binding_estimate_create_sets_material_and_work",
    "test_binding_estimate_zero_matches_cost_report_zero",
    "test_binding_estimate_factory_returns_zero_without_binding",
    "test_binding_estimate_factory_uses_staple_price_and_salary",
    "test_binding_estimate_factory_prices_bobbin_on_long_edge",
    "test_binding_estimate_factory_prices_bobbin_on_longest_block",
    "test_binding_estimate_factory_prices_strip_pieces",
    "test_binding_estimate_factory_rejects_missing_spring",
    "test_binding_estimate_factory_rejects_strip_shorter_than_binding",
    "test_accountant_uses_binding_estimate_not_product_binding",
]


def _spec(width: int, height: int, *, chroma_id: int = 1) -> PageSpecification:
    return PageSpecification(
        target=Format(name="page", height=height, width=width),
        paper_type=PaperType("offset"),
        paper_density=PaperDensity(80),
        chroma=Chroma(
            id=ChromaID(chroma_id),
            name=f"0+0-{chroma_id}",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        ),
        lamination=Lamination.DONT,
        film_id=None,
        die_cut=False,
        edges=Edges(id=EdgesID(1), name="", bleeds=0, spacing=0),
    )


def _product(pages: dict[PageSpecification, int], binding) -> Product:
    return Product(
        parts_markup=Percent(0),
        pages=pages,
        operations=(),
        binding=binding,
    )


def test_binding_estimate_create_sets_material_and_work() -> None:
    """create stores material and work and zeros startup and markup."""
    report = BindingEstimate.create(
        material=Money(Decimal("10")),
        work=Money(Decimal("3")),
    ).cost_report()
    assert report.material == Money(Decimal("10"))
    assert report.work == Money(Decimal("3"))
    assert report.startup == Money.zero()
    assert report.markup == Money.zero()


def test_binding_estimate_zero_matches_cost_report_zero() -> None:
    """zero() is the same four zeros as CostReport.zero()."""
    assert BindingEstimate.zero().cost_report() == CostReport.zero()


def test_binding_estimate_factory_returns_zero_without_binding() -> None:
    """No binding yields a zero report without a spring catalog."""
    product = _product({_spec(148, 210): 1}, None)
    estimate = BindingEstimateFactory(InMemorySpringRepository()).for_product(
        product
    )
    assert estimate.cost_report() == CostReport.zero()


def test_binding_estimate_factory_uses_staple_price_and_salary() -> None:
    """Staple material and salary come from the binding fields."""
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("10")),
        salary=Money(Decimal("3")),
    )
    product = _product({_spec(148, 210): 1}, binding)
    report = BindingEstimateFactory(InMemorySpringRepository()).for_product(
        product
    ).cost_report()
    assert report.material == Money(Decimal("10"))
    assert report.work == Money(Decimal("3"))


def test_binding_estimate_factory_prices_bobbin_on_long_edge() -> None:
    """Bobbin 100 and 148×210 LONG yields material 21 before tax."""
    springs = InMemorySpringRepository()
    spring_id = springs.add("бабина", Money(Decimal(100)), SpringKind.BOBBIN, None)
    product = _product(
        {_spec(148, 210): 1},
        SpiralBinding(
            side=BindingSide.LONG, spring_id=spring_id, salary=Money(Decimal("3"))
        ),
    )
    estimate = BindingEstimateFactory(springs).for_product(product)
    report = Accountant().product_cost_report(
        product, (), binding_estimate=estimate
    )
    assert report.material == Money(Decimal("21"))
    assert report.work == Money(Decimal("3"))


def test_binding_estimate_factory_prices_bobbin_on_longest_block() -> None:
    """Two LONG blocks 148×210 and 210×297 yield material 29.70."""
    springs = InMemorySpringRepository()
    spring_id = springs.add("бабина", Money(Decimal(100)), SpringKind.BOBBIN, None)
    product = _product(
        {_spec(148, 210): 1, _spec(210, 297, chroma_id=2): 1},
        SpiralBinding(
            side=BindingSide.LONG, spring_id=spring_id, salary=Money.zero()
        ),
    )
    report = BindingEstimateFactory(springs).for_product(product).cost_report()
    assert report.material == Money(Decimal("29.70"))


def test_binding_estimate_factory_prices_strip_pieces() -> None:
    """Strip 40 / 500 mm on a 210 mm binding yields material 20."""
    springs = InMemorySpringRepository()
    spring_id = springs.add(
        "полоска", Money(Decimal(40)), SpringKind.STRIP, 500
    )
    product = _product(
        {_spec(148, 210): 1},
        SpiralBinding(
            side=BindingSide.LONG, spring_id=spring_id, salary=Money.zero()
        ),
    )
    report = BindingEstimateFactory(springs).for_product(product).cost_report()
    assert report.material == Money(Decimal(20))


def test_binding_estimate_factory_rejects_missing_spring() -> None:
    """Unknown spring_id raises SpringNotFound."""
    product = _product(
        {_spec(148, 210): 1},
        SpiralBinding(
            side=BindingSide.LONG, spring_id=SpringID(1), salary=Money.zero()
        ),
    )
    with pytest.raises(SpringNotFound):
        BindingEstimateFactory(InMemorySpringRepository()).for_product(product)


def test_binding_estimate_factory_rejects_strip_shorter_than_binding() -> None:
    """100 mm strip cannot cover a 148 mm SHORT binding."""
    springs = InMemorySpringRepository()
    spring_id = springs.add(
        "полоска", Money(Decimal(40)), SpringKind.STRIP, 100
    )
    product = _product(
        {_spec(148, 210): 1},
        SpiralBinding(
            side=BindingSide.SHORT, spring_id=spring_id, salary=Money.zero()
        ),
    )
    with pytest.raises(InvalidInput):
        BindingEstimateFactory(springs).for_product(product)


def test_accountant_uses_binding_estimate_not_product_binding() -> None:
    """The accountant adds the estimate, not staple material_price and salary."""
    product = _product(
        {_spec(148, 210): 1},
        StapleBinding(
            side=BindingSide.LONG,
            material_price=Money(Decimal("10")),
            salary=Money(Decimal("3")),
        ),
    )
    estimate = BindingEstimate.create(
        material=Money(Decimal("99")),
        work=Money(Decimal("1")),
    )
    report = Accountant().product_cost_report(
        product, (), binding_estimate=estimate
    )
    assert report.material == Money(Decimal("99"))
    assert report.work == Money(Decimal("1"))
