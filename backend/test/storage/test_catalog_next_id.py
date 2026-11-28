"""Catalog ``next_id`` backed by PostgreSQL sequences."""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.new_core.equipment.printer import PrinterID
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.spring import SpringID
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.test.storage.catalog_insert import insert_printer
from backend.test.storage.helpers import sample_printer
from backend.test.new_core.in_memory_repositories import (
    InMemoryPrinterRepository,
)
from backend.test.new_core.test_print_run import build_worked_run


__all__ = [
    "test_next_id_starts_at_zero_and_advances",
    "test_next_id_follows_max_existing_id",
    "test_in_memory_next_id_skips_prefilled_keys",
    "test_in_memory_next_id_advances_monotonically",
    "test_film_next_id_starts_at_zero_and_advances",
]

def test_next_id_starts_at_zero_and_advances(db_session: Session):
    """Sequence first value is zero and moves independently of saves.


    :param db_session: the db session.
    """
    repo = SqlPrinterRepository(db_session)
    assert repo.next_id() == PrinterID(0)
    assert repo.next_id() == PrinterID(1)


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


def test_in_memory_next_id_skips_prefilled_keys():
    """Pre-filled catalog rows do not get duplicated ids

    from ``next_id``.
    """
    _run, _, _, _, ctx = build_worked_run()
    repo = InMemoryPrinterRepository(items=dict(ctx.printers))
    assert repo.next_id() == PrinterID(0)


def test_in_memory_next_id_advances_monotonically():
    """Handles test in memory generate id advances monotonically.
    """
    repo = InMemoryPrinterRepository()
    assert repo.next_id() == PrinterID(0)
    assert repo.next_id() == PrinterID(1)


def test_film_next_id_starts_at_zero_and_advances(db_session: Session) -> None:
    """Material catalog sequences start at zero like equipment.

    :param db_session: the db session.
    """
    assert SqlFilmRepository(db_session).next_id() == FilmID(0)
    assert SqlSheetRepository(db_session).next_id() == SheetID(0)
    assert SqlSpringRepository(db_session).next_id() == SpringID(0)
    assert SqlFilmRepository(db_session).next_id() == FilmID(1)
