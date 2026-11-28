"""Catalog ``next_id`` backed by PostgreSQL sequences."""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.new_core.equipment.printer import PrinterID
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.test.storage.catalog_insert import insert_printer
from backend.test.storage.helpers import sample_printer


__all__ = [
    "test_next_id_follows_max_existing_id",
]


def test_next_id_follows_max_existing_id(db_session: Session):
    """After setval sync, ``nextval`` returns one past the highest stored id.

    :param db_session: the db session.
    """
    repo = SqlPrinterRepository(db_session)
    printer = sample_printer(10, "№ 10")
    insert_printer(db_session, printer)
    db_session.commit()
    db_session.execute(
        text(
            "SELECT setval('printer_id_seq', "
            "(SELECT MAX(id) FROM printers), true)"
        ),
    )
    db_session.commit()
    assert repo.next_id() == PrinterID(11)