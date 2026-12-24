"""Commit and rollback of order writes on a request session."""

import pytest
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.staple import StapleNotFound
from backend.new_core.order import OrderFactory, OrderService
from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.test.new_core.test_print_run import print_run_factory
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.pricing import (
    BindingEstimateFactory,
    OrderPricing,
    PricingStrategyFactory,
)
from backend.new_core.product import Product
from backend.storage.database import Database
from backend.storage.equipment.cutter import SqlCutterRepository
from backend.storage.equipment.laminator import SqlLaminatorRepository
from backend.storage.equipment.printer import SqlPrinterRepository
from backend.storage.equipment.glue_binder import SqlGlueBinderRepository
from backend.storage.equipment.spiral_binder import SqlSpiralBinderRepository
from backend.storage.equipment.staple_binder import SqlStapleBinderRepository
from backend.storage.materials.film import SqlFilmRepository
from backend.storage.materials.sheet import SqlSheetRepository
from backend.storage.materials.glue import SqlGlueRepository
from backend.storage.materials.spring import SqlSpringRepository
from backend.storage.materials.staple import SqlStapleRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.personal.cutter_operator import SqlCutterOperatorRepository
from backend.storage.personal.die_cutter_operator import (
    SqlDieCutterOperatorRepository,
)
from backend.storage.personal.glue_operator import SqlGlueOperatorRepository
from backend.storage.personal.laminator_operator import (
    SqlLaminatorOperatorRepository,
)
from backend.storage.personal.press_operator import SqlPressOperatorRepository
from backend.storage.personal.spiral_operator import SqlSpiralOperatorRepository
from backend.storage.personal.staple_operator import SqlStapleOperatorRepository
from backend.storage.reference.repository import SqlReferenceRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.repository_contracts.order_seed import (
    CONTRACT_STAPLE_BINDING,
    persist_ctx_catalogs,
    persist_staple_binding_catalogs,
)
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order, product_from_run


__all__ = [
    "test_committed_save_is_visible_on_a_new_session",
    "test_uncommitted_save_is_invisible_on_a_new_session",
    "test_uncommitted_save_does_not_rewind_order_id_sequence",
    "test_uncommitted_replace_does_not_consume_print_run_id",
    "test_save_with_staple_binding_is_visible_after_commit",
    "test_replace_with_staple_binding_is_visible_after_commit",
    "test_save_without_binding_through_order_service_persists",
    "test_invalid_count_does_not_leave_an_order_row",
    "test_missing_catalog_does_not_leave_an_order_row",
    "test_peek_after_committed_save_returns_next_id",
    "test_save_raises_when_peeked_id_already_committed",
]


def _order_service(session: Session) -> OrderService:
    """Builds :class:`OrderService` with the same wiring as HTTP DI.

    :param session: database session.

    :return: the OrderService result.
    """
    orders = SqlOrderRepository(session)
    cutters = SqlCutterRepository(session)
    films = SqlFilmRepository(session)
    laminators = SqlLaminatorRepository(session)
    sheets = SqlSheetRepository(session)
    print_runs = PrintRunFactory(cutters, films, laminators, sheets)
    return OrderService(
        orders,
        OrderFactory(orders, print_runs),
        OrderPricing(
            PricingStrategyFactory(
                SqlPrinterRepository(session),
                SqlPressOperatorRepository(session),
                laminators,
                SqlLaminatorOperatorRepository(session),
                cutters,
                SqlCutterOperatorRepository(session),
                SqlDieCutterOperatorRepository(session),
                films,
                sheets,
            ),
            BindingEstimateFactory(
                SqlStapleRepository(session),
                SqlStapleOperatorRepository(session),
                SqlStapleBinderRepository(session),
                SqlGlueRepository(session),
                SqlGlueOperatorRepository(session),
                SqlGlueBinderRepository(session),
                SqlSpringRepository(session),
                SqlSpiralOperatorRepository(session),
                SqlSpiralBinderRepository(session),
            ),
        ),
        SqlReferenceRepository(session),
    )


def _take_on_new_session(ph_database: Database, order_id: OrderID) -> Order:
    """Loads an order on a session that never saw the writer's flush.

    :param ph_database: the ph database.
    :param order_id: id of the order.

    :return: the Order result.
    """
    session = ph_database.session_factory()
    try:
        return SqlOrderRepository(session).take(order_id)
    finally:
        session.close()


def _staple_bound(prepared) -> Product:
    """Copies a worked-run product and attaches the contract staple binding.

    :param prepared: product and productions from ``product_from_run``.

    :return: the Product result.
    """
    return Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=prepared.product.binding_markup,
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=CONTRACT_STAPLE_BINDING,
    )


def test_committed_save_is_visible_on_a_new_session(
    db_session: Session,
    ph_database: Database,
):
    """Successful save plus commit stores the order and its print runs.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    order = make_order(
        8,
        content_from_run(run, spec, count=2),
        sheets=ctx.sheets,
    )
    SqlOrderRepository(db_session).save(order)
    db_session.commit()

    stored = _take_on_new_session(ph_database, order.id)
    assert stored == order
    assert len(stored.print_runs) == 1


def test_uncommitted_save_is_invisible_on_a_new_session(
    db_session: Session,
    ph_database: Database,
):
    """A save that never commits is not visible on another session.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    order = make_order(
        4,
        content_from_run(run, spec, count=2),
        sheets=ctx.sheets,
    )
    SqlOrderRepository(db_session).save(order)

    with pytest.raises(OrderNotFound):
        _take_on_new_session(ph_database, order.id)


def test_uncommitted_save_does_not_rewind_order_id_sequence(
    db_session: Session,
    ph_database: Database,
):
    """Peek advances in the writer session after flush; other sessions wait for commit.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    orders = SqlOrderRepository(db_session)
    order = make_order(
        0,
        content_from_run(run, spec, count=1),
        sheets=ctx.sheets,
    )

    assert orders.next_id() == OrderID(0)
    orders.save(order)
    assert orders.next_id() == OrderID(1)

    other = ph_database.session_factory()
    try:
        assert SqlOrderRepository(other).next_id() == OrderID(0)
    finally:
        other.close()


def test_uncommitted_replace_does_not_consume_print_run_id(
    db_session: Session,
    ph_database: Database,
):
    """A replace that never commits leaves the stored print-run id counter.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    content = content_from_run(run, spec, count=1)
    order = make_order(1, content, sheets=ctx.sheets)
    SqlOrderRepository(db_session).save(order)
    db_session.commit()

    existing = SqlOrderRepository(db_session).take(order.id)
    extra_runs, next_id = print_run_factory(ctx).assemble_print_runs(
        existing.product,
        existing.count,
        content.productions,
        starting_run_id=existing.next_print_run_id,
    )
    existing.replace(
        existing.product,
        existing.count,
        existing.description,
        extra_runs,
        next_id,
    )
    SqlOrderRepository(db_session).replace(existing)

    reloaded = _take_on_new_session(ph_database, order.id)
    extra_runs, next_id = print_run_factory(ctx).assemble_print_runs(
        reloaded.product,
        reloaded.count,
        content.productions,
        starting_run_id=reloaded.next_print_run_id,
    )
    assert extra_runs[0].id == PrintRunID(1)


def test_save_with_staple_binding_is_visible_after_commit(
    db_session: Session,
    ph_database: Database,
):
    """Saving a staple-bound product commits the graph for a later take.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    persist_staple_binding_catalogs(db_session)
    prepared = product_from_run(run, spec)
    order_id = _order_service(db_session).save(
        _staple_bound(prepared),
        prepared.productions,
        count=1,
    )
    db_session.commit()

    stored = _take_on_new_session(ph_database, order_id)
    assert stored.product.binding == CONTRACT_STAPLE_BINDING
    assert len(stored.print_runs) == 1


def test_replace_with_staple_binding_is_visible_after_commit(
    db_session: Session,
    ph_database: Database,
):
    """Replacing an existing order with staple binding stores the new graph.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    persist_staple_binding_catalogs(db_session)
    prepared = product_from_run(run, spec)
    service = _order_service(db_session)
    order_id = service.save(prepared.product, prepared.productions, count=1)
    db_session.commit()

    service.replace(
        order_id,
        OrderContent(
            product=_staple_bound(prepared),
            count=1,
            productions=prepared.productions,
        ),
    )
    db_session.commit()

    stored = _take_on_new_session(ph_database, order_id)
    assert stored.product.binding == CONTRACT_STAPLE_BINDING
    assert len(stored.print_runs) == 1


def test_save_without_binding_through_order_service_persists(
    db_session: Session,
    ph_database: Database,
):
    """A plain worked-run product is visible after commit.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    prepared = product_from_run(run, spec)
    order_id = _order_service(db_session).save(
        prepared.product,
        prepared.productions,
        count=1,
    )
    db_session.commit()

    stored = _take_on_new_session(ph_database, order_id)
    assert stored.product.binding is None
    assert len(stored.print_runs) == 1


def test_invalid_count_does_not_leave_an_order_row(
    db_session: Session,
    ph_database: Database,
):
    """Count 0 raises and a new session has no order row.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    prepared = product_from_run(run, spec)

    with pytest.raises(InvalidInput):
        _order_service(db_session).save(
            prepared.product,
            prepared.productions,
            count=0,
        )

    other = ph_database.session_factory()
    try:
        assert SqlOrderRepository(other).take_latest(10) == ()
    finally:
        other.close()


def test_missing_catalog_does_not_leave_an_order_row(
    db_session: Session,
    ph_database: Database,
):
    """A missing staple id raises and a new session has no order row.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    prepared = product_from_run(run, spec)

    with pytest.raises(StapleNotFound):
        _order_service(db_session).save(
            _staple_bound(prepared),
            prepared.productions,
            count=1,
        )

    other = ph_database.session_factory()
    try:
        assert SqlOrderRepository(other).take_latest(10) == ()
    finally:
        other.close()


def test_peek_after_committed_save_returns_next_id(
    db_session: Session,
    ph_database: Database,
):
    """Committed save advances the peeked next order id in SQL storage.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    prepared = product_from_run(run, spec)
    service = _order_service(db_session)
    orders = SqlOrderRepository(db_session)

    assert orders.next_id() == OrderID(0)
    order_id = service.save(prepared.product, prepared.productions, count=1)
    db_session.commit()
    assert order_id == OrderID(0)
    assert orders.next_id() == OrderID(1)
    assert _take_on_new_session(ph_database, order_id).id == OrderID(0)


def test_save_raises_when_peeked_id_already_committed(
    db_session: Session,
    ph_database: Database,
):
    """A stale peek id that another session committed raises ``OrderIdOccupied``.

    :param db_session: the db session.
    :param ph_database: the ph database.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    orders = SqlOrderRepository(db_session)
    content = content_from_run(run, spec, count=1)

    peeked = orders.next_id()
    assert peeked == OrderID(0)

    other = ph_database.session_factory()
    try:
        SqlOrderRepository(other).save(
            make_order(peeked.value, content, sheets=ctx.sheets),
        )
        other.commit()
    finally:
        other.close()

    with pytest.raises(OrderIdOccupied) as exc_info:
        orders.save(make_order(peeked.value, content, sheets=ctx.sheets))
    assert exc_info.value.order_id == peeked

    verify = ph_database.session_factory()
    try:
        stored = SqlOrderRepository(verify).take_latest(10)
        assert len(stored) == 1
        assert stored[0].id == peeked
    finally:
        verify.close()
