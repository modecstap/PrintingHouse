"""Part load mapping rejects incomplete stored operations."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.new_core.errors import InvalidInput
from backend.storage.part.mapping import load_page, persist_page
from backend.storage.part.tables import PartOperationRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.helpers import product_from_run


__all__ = [
    "test_load_page_rejects_missing_print",
]


def test_load_page_rejects_missing_print(db_session: Session):
    """Deleting stored print operations surfaces ``ProductionSetup: нет печати``.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run)
    spec = run.specification
    setup = prepared.productions[spec]
    count = prepared.product.pages[spec]

    with db_session.begin():
        part_id = persist_page(db_session, spec, count, setup)

    with db_session.begin():
        db_session.execute(
            delete(PartOperationRow).where(PartOperationRow.part_id == part_id),
        )

    with pytest.raises(InvalidInput, match="ProductionSetup: нет печати"):
        load_page(db_session, part_id)