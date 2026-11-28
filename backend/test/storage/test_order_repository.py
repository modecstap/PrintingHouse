"""Order repository persistence against PostgreSQL."""

from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.new_core.materials.factory import SpringFactory
from backend.new_core.materials.spring import SpringKind
from backend.new_core.order.binding import BindingSide, SpiralBinding, StapleBinding
from backend.new_core.order.order import OrderContent, OrderID, page_productions
from backend.new_core.order.product import Product
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.order.tables import OrderBlockRow
from backend.storage.part.tables import PartRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import content_from_run, make_order, product_from_run


__all__ = [
    "test_save_take_round_trips_parts_markup_on_order",
    "test_save_then_take_round_trips_full_graph",
    "test_save_print_only_graph_round_trips",
    "test_second_save_same_id_raises_order_id_occupied",
    "test_take_missing_raises_order_not_found",
    "test_next_id_starts_at_zero_and_advances",
    "test_save_with_unknown_printer_raises_integrity_error",
    "test_replace_updates_count_and_product",
    "test_replace_updates_description_and_count_keeps_created_at",
    "test_replace_missing_raises_order_not_found",
    "test_take_latest_orders_by_descending_id",
    "test_save_take_round_trips_staple_and_keeps_sheet_count",
    "test_save_take_round_trips_spiral_binding",
    "test_replace_without_binding_clears_it",
    "test_delete_removes_order_parts_and_print_runs",
    "test_delete_missing_raises_order_not_found",
]


def _staple_long_order_id() -> int:
    return 30


def _staple_long_graph():
    """Page 148×210 on sheet 296×420, staple LONG, seven sheets."""
    run, _, _, _, ctx = build_worked_run(
        target_width=148,
        target_height=210,
        press_width=296,
        press_height=420,
        with_laminate=False,
        with_cut=False,
    )
    binding = StapleBinding(
        side=BindingSide.LONG,
        material_price=Money(Decimal("10")),
        salary=Money(Decimal("3")),
    )
    spec = run.specification
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )
    content = OrderContent(
        product=product,
        count=1,
        productions={spec: run.production},
    )
    return binding, spec, content, ctx

def test_save_take_round_trips_parts_markup_on_order(db_session: Session):
    """``parts_markup`` persists on the order row, not on parts.


    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    prepared = product_from_run(run, parts_markup=Percent(17))
    order = make_order(
        20,
        content_from_run(
            run,
            count=3,
            description="наценка",
            parts_markup=Percent(17),
        ),
    )

    with db_session.begin():
        repo.save(order)

    loaded = repo.take(OrderID(20))
    assert loaded.product.parts_markup == Percent(17)
    assert loaded.product.pages == prepared.product.pages
    assert page_productions(loaded) == prepared.productions


def test_save_then_take_round_trips_full_graph(db_session: Session):
    """Insert-only save reloads nested parts, operations,

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(
        5,
        content_from_run(run, count=4, description="полный граф"))

    with db_session.begin():
        repo.save(order)

    loaded = repo.take(OrderID(5))
    assert loaded == order


def test_save_print_only_graph_round_trips(db_session: Session):
    """A print-only block still round-trips.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(2, content_from_run(run, count=1))

    with db_session.begin():
        repo.save(order)

    assert repo.take(OrderID(2)) == order


def test_second_save_same_id_raises_order_id_occupied(db_session: Session):
    """Duplicate id becomes ``OrderIdOccupied`` with Russian text.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(7, content_from_run(run, count=1))

    with db_session.begin():
        repo.save(order)

    with pytest.raises(OrderIdOccupied, match="save: заказ уже есть, id=7"):
        with db_session.begin():
            repo.save(order)


def test_take_missing_raises_order_not_found(db_session: Session):
    """Missing id uses ``take: заказа нет``.

    :param db_session: the db session.
    """
    repo = SqlOrderRepository(db_session)
    with pytest.raises(OrderNotFound, match="take: заказа нет, id=99"):
        repo.take(OrderID(99))


def test_next_id_starts_at_zero_and_advances(db_session: Session):
    """Sequence first value is zero and moves independently of saves.

    :param db_session: the db session.
    """
    repo = SqlOrderRepository(db_session)
    assert repo.next_id() == OrderID(0)

    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    with db_session.begin():
        repo.save(
            make_order(
                0,
                content_from_run(run, count=1)))

    assert repo.next_id() == OrderID(1)


def test_save_with_unknown_printer_raises_integrity_error(db_session: Session):
    """Catalog FK violations stay ``IntegrityError``.

    :param db_session: the db session.
    """
    run, _, _, _, _ctx = build_worked_run()
    repo = SqlOrderRepository(db_session)
    order = make_order(3, content_from_run(run, count=1))

    with pytest.raises(IntegrityError):
        with db_session.begin():
            repo.save(order)


def test_replace_updates_count_and_product(db_session: Session):
    """Replace keeps order id and overwrites count and blocks.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(6, content_from_run(run, count=2))

    with db_session.begin():
        repo.save(order)

    updated = make_order(
        6,
        content_from_run(run, count=9, description=order.description),
        created_at=order.created_at,
    )
    with db_session.begin():
        repo.replace(updated)

    loaded = repo.take(OrderID(6))
    assert loaded.count == 9
    assert loaded.id == OrderID(6)


def test_replace_updates_description_and_count_keeps_created_at(db_session: Session):
    """Replace changes description and count but not created_at.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(
        12,
        content_from_run(run, count=2, description="до"))

    with db_session.begin():
        repo.save(order)
        original_created_at = repo.take(OrderID(12)).created_at

    updated = make_order(
        12,
        content_from_run(run, count=5, description="после"),
        created_at=original_created_at,
    )
    with db_session.begin():
        repo.replace(updated)

    loaded = repo.take(OrderID(12))
    assert loaded.description == "после"
    assert loaded.count == 5
    assert loaded.created_at == original_created_at


def test_replace_missing_raises_order_not_found(db_session: Session):
    """Missing id on replace uses ``replace: заказа нет``.

    :param db_session: the db session.
    """
    repo = SqlOrderRepository(db_session)
    run, _, _, _, _ctx = build_worked_run()
    order = make_order(11, content_from_run(run, count=1))
    with pytest.raises(OrderNotFound, match="replace: заказа нет, id=11"):
        with db_session.begin():
            repo.replace(order)


def test_take_latest_orders_by_descending_id(db_session: Session):
    """``take_latest`` returns the highest ids first.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    with db_session.begin():
        repo.save(
            make_order(
                1,
                content_from_run(run, count=1)))
        repo.save(
            make_order(
                10,
                content_from_run(run, count=2)))

    latest = repo.take_latest(2)
    assert [order.id.value for order in latest] == [10, 1]


def test_save_take_round_trips_staple_and_keeps_sheet_count(db_session: Session):
    """Staple binding, spread imposition, and sheet count survive save and take.

    :param db_session: the db session.
    """
    binding, spec, content, ctx = _staple_long_graph()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order = make_order(_staple_long_order_id(), content)

    with db_session.begin():
        repo.save(order)

    loaded = repo.take(OrderID(_staple_long_order_id()))
    run = loaded.print_runs[0]
    assert loaded.product.binding == binding
    assert loaded.product.pages[spec] == 7
    assert run.page_needed == 8
    assert run.imposition.spread.width == 296
    assert run.imposition.spread.height == 210
    assert run.imposition.count() == 2

    latest = repo.take_latest(1)[0]
    assert latest.product.binding == binding


def test_save_take_round_trips_spiral_binding(db_session: Session):
    """Spiral binding stores ``spring_id`` and omits material price.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(
        with_laminate=False,
        with_cut=False,
    )
    insert_catalogs_from_ctx(db_session, ctx)
    spring_repo = SqlSpringRepository(db_session)
    spring = SpringFactory(spring_repo).create(
        "бабина",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        length=None,
    )
    spring_repo.save(spring)
    spring_id = spring.id
    db_session.commit()
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=spring_id,
        salary=Money(Decimal("3")),
    )
    spec = run.specification
    product = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
        binding=binding,
    )
    content = OrderContent(
        product=product,
        count=1,
        productions={spec: run.production},
    )
    repo = SqlOrderRepository(db_session)
    order_id = 31
    order = make_order(order_id, content)

    with db_session.begin():
        repo.save(order)

    loaded = repo.take(OrderID(order_id))
    assert loaded.product.binding == binding


def test_replace_without_binding_clears_it(db_session: Session):
    """Replace with a product without binding clears stored binding columns.

    :param db_session: the db session.
    """
    binding, spec, content, ctx = _staple_long_graph()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order_id = _staple_long_order_id()
    order = make_order(order_id, content)

    with db_session.begin():
        repo.save(order)

    plain = Product(
        parts_markup=Percent(0),
        pages={spec: 7},
        operations=(),
    )
    updated = make_order(
        order_id,
        OrderContent(
            product=plain,
            count=1,
            productions=content.productions,
        ),
        created_at=order.created_at,
    )
    with db_session.begin():
        repo.replace(updated)

    loaded = repo.take(OrderID(order_id))
    run = loaded.print_runs[0]
    assert loaded.product.binding is None
    assert loaded.product.pages[spec] == 7
    assert run.page_needed == 7
    assert run.imposition.spread.width == 148
    assert run.imposition.spread.height == 210
    assert run.imposition.count() == 4


def test_delete_removes_order_parts_and_print_runs(db_session: Session):
    """Delete drops the order row and orphan product parts.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    repo = SqlOrderRepository(db_session)
    order_id = OrderID(40)
    order = make_order(order_id.value, content_from_run(run, count=2))

    with db_session.begin():
        repo.save(order)
        part_ids = db_session.execute(
            select(OrderBlockRow.part_id).where(
                OrderBlockRow.order_id == order_id.value,
            ),
        ).scalars().all()
    assert part_ids

    with db_session.begin():
        repo.delete(order_id)

    with pytest.raises(OrderNotFound, match="take: заказа нет, id=40"):
        repo.take(order_id)
    for part_id in part_ids:
        assert db_session.get(PartRow, part_id) is None


def test_delete_missing_raises_order_not_found(db_session: Session):
    """Missing id on delete uses ``delete: заказа нет``.

    :param db_session: the db session.
    """
    repo = SqlOrderRepository(db_session)
    with pytest.raises(OrderNotFound, match="delete: заказа нет, id=88"):
        with db_session.begin():
            repo.delete(OrderID(88))
