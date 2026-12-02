"""Part load mapping allows parts without print operations."""

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.new_core.operations.print.print import Print
from backend.storage.part.mapping import load_page, persist_page
from backend.storage.part.tables import PartOperationRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import product_from_run


__all__ = [
    "test_load_page_without_print",
    "test_load_page_round_trips_operations_without_print",
]


def test_load_page_without_print(db_session: Session):
    """A part with no print operation loads with empty print in operations.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run, spec)
    count = prepared.product.pages[spec]

    with db_session.begin():
        part_id = persist_page(
            db_session,
            spec,
            count,
            run.imposition.press_sheet,
            run.operations,
        )

    with db_session.begin():
        db_session.execute(
            delete(PartOperationRow).where(
                PartOperationRow.part_id == part_id,
                PartOperationRow.kind == "print",
            ),
        )

    _loaded_spec, loaded_count, _sheet, operations = load_page(db_session, part_id)
    assert loaded_count == count
    assert not any(isinstance(op, Print) for op in operations)


def test_load_page_round_trips_operations_without_print(db_session: Session):
    """``load_page`` returns operation counts that match what was stored.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run, spec)
    count = prepared.product.pages[spec]

    with db_session.begin():
        part_id = persist_page(
            db_session,
            spec,
            count,
            run.imposition.press_sheet,
            run.operations,
        )

    _loaded_spec, loaded_count, sheet, operations = load_page(db_session, part_id)
    assert loaded_count == count
    assert sheet == run.imposition.press_sheet
    assert operations == run.operations