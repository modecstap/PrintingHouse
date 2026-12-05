"""SQL catalog seed and worked-run order samples for order contracts."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from decimal import Decimal

from backend.new_core.chroma import Chroma
from backend.new_core.coating import CoatingAlreadyExists
from backend.new_core.edges import Edges
from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.product import BindingSide, Product, StapleBinding
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.coating.coating_repository import SqlCoatingRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.personal.cutter_operator_repository import SqlCutterOperatorRepository
from backend.storage.personal.die_cutter_operator_repository import SqlDieCutterOperatorRepository
from backend.storage.personal.laminator_operator_repository import SqlLaminatorOperatorRepository
from backend.storage.equipment.staple_binder_repository import SqlStapleBinderRepository
from backend.storage.materials.staple_repository import SqlStapleRepository
from backend.storage.personal.press_operator_repository import SqlPressOperatorRepository
from backend.storage.personal.staple_operator_repository import SqlStapleOperatorRepository
from backend.test.new_core.test_print_run import _RunPricingFixtures, build_worked_run
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.storage.helpers import (
    TEST_ORDER_CREATED_AT,
    content_from_run,
    make_order,
    product_from_run,
)

__all__ = [
    "SEED_CHROMA",
    "SEED_EDGES",
    "CONTRACT_STAPLE_BINDING",
    "build_contract_order",
    "build_order_with_staple_binding",
    "build_pages_without_print_runs",
    "persist_ctx_catalogs",
    "persist_staple_binding_catalogs",
]

CONTRACT_STAPLE_BINDING = StapleBinding(
    side=BindingSide.LONG,
    staple_id=StapleID(1),
    operator_id=StapleOperatorID(2),
    binder_id=StapleBinderID(3),
    staple_count=2,
)

SEED_EDGES = Edges(name="", bleeds=0, spacing=0)
SEED_CHROMA = Chroma(
    name="4+0",
    cyan=Percent(100),
    magenta=Percent(100),
    yellow=Percent(100),
    black=Percent(100),
)

_CTX_REPOS: tuple[type[Any], str] = (
    (SqlPrinterRepository, "printers"),
    (SqlPressOperatorRepository, "press_operators"),
    (SqlLaminatorRepository, "laminators"),
    (SqlLaminatorOperatorRepository, "laminator_operators"),
    (SqlCutterRepository, "cutters"),
    (SqlCutterOperatorRepository, "cutter_operators"),
    (SqlDieCutterOperatorRepository, "die_cut_operators"),
    (SqlFilmRepository, "films"),
    (SqlSheetRepository, "sheets"),
)


def persist_staple_binding_catalogs(session: Session) -> None:
    """Persists staple, operator, and binder rows used by ``CONTRACT_STAPLE_BINDING``."""
    repos = (
        (SqlStapleRepository, Staple(StapleID(1), "contract-staple", Money(Decimal("5")))),
        (
            SqlStapleOperatorRepository,
            StapleOperator(
                StapleOperatorID(2),
                "contract-staple-op",
                Money(Decimal("100")),
            ),
        ),
        (
            SqlStapleBinderRepository,
            StapleBinder(StapleBinderID(3), "contract-staple-binder", Money(Decimal("50"))),
        ),
    )
    for repo_cls, entity in repos:
        CommitAfterMutation(repo_cls(session), session).save(entity)


def persist_ctx_catalogs(session: Session, ctx: _RunPricingFixtures) -> None:
    """Mirrors ``build_worked_run`` catalogs into SQL via protocol ``save``/``new``."""
    coatings_repo = CommitAfterMutation(SqlCoatingRepository(session), session)
    seen_coating_names: set[str] = set()
    for film in ctx.films.values():
        name = film.coating.name
        if name in seen_coating_names:
            continue
        try:
            coatings_repo.new(film.coating)
        except CoatingAlreadyExists:
            pass
        seen_coating_names.add(name)
    for repo_cls, attr in _CTX_REPOS:
        repo = CommitAfterMutation(repo_cls(session), session)
        for entity in getattr(ctx, attr).values():
            repo.save(entity)  # type: ignore[attr-defined]
    CommitAfterMutation(SqlEdgesRepository(session), session).new(SEED_EDGES)
    CommitAfterMutation(SqlChromaRepository(session), session).new(SEED_CHROMA)


def build_contract_order(
    order_id: int,
    *,
    count: int = 1,
    description: str = "",
) -> tuple[Order, _RunPricingFixtures]:
    """One worked-run order with ``parts_markup=Percent(17)`` for contract tests."""
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(
        order_id,
        content_from_run(
            run,
            spec,
            count=count,
            description=description,
            parts_markup=Percent(17),
        ),
    )
    return order, ctx


def build_pages_without_print_runs(
    order_id: int,
    *,
    count: int = 1,
) -> tuple[Order, _RunPricingFixtures]:
    """Worked-run product pages with deliberately empty ``print_runs``."""
    run, _, _, _, ctx, spec = build_worked_run()
    content = content_from_run(run, spec, count=count)
    order = Order(
        id=OrderID(order_id),
        product=content.product,
        count=content.count,
        description=content.description,
        created_at=TEST_ORDER_CREATED_AT,
    )
    return order, ctx


def build_order_with_staple_binding(
    order_id: int,
) -> tuple[Order, _RunPricingFixtures]:
    """Full worked-run graph with staple binding on the product."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    product = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(0),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=CONTRACT_STAPLE_BINDING,
    )
    order = make_order(
        order_id,
        OrderContent(
            product=product,
            count=1,
            description="staple-bound",
            productions=prepared.productions,
        ),
    )
    return order, ctx