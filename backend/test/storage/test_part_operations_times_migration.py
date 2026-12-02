"""Backfill ``part_operations.times`` on upgrade."""

from __future__ import annotations

import os

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, insert, text
from sqlalchemy.orm import Session, sessionmaker

import psycopg

from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.db_config import DBConfig
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.order.tables import OrderBlockRow, OrderRow
from backend.storage.part.tables import (
    PartCutRow,
    PartLaminateRow,
    PartOperationRow,
    PartPrintRow,
    PartRow,
)
from backend.storage.print_run.tables import PrintRunRow
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.storage.catalog_insert import insert_catalogs_from_ctx
from backend.test.storage.conftest import ALEMBIC_INI, BACKEND_ROOT, MAINTENANCE_URL
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, WORKED_PAGE_COUNT

__all__ = [
    "test_upgrade_backfills_times_on_print_run_and_block_parts",
    "test_missing_cutter_stops_upgrade",
]

_DB_NAME = "PH_part_times_mig"
_PREVIOUS = "d7e2a4f93b10"
_HEAD = "a1c9e7f84d12"


def _config() -> DBConfig:
    return DBConfig(
        user="postgres",
        password="postgres",
        host="localhost",
        port=5432,
        db_name=_DB_NAME,
    )


def _recreate() -> None:
    with psycopg.connect(MAINTENANCE_URL, autocommit=True) as conn:
        conn.execute(f'DROP DATABASE IF EXISTS "{_DB_NAME}" WITH (FORCE)')
        conn.execute(f'CREATE DATABASE "{_DB_NAME}"')


def _drop() -> None:
    with psycopg.connect(MAINTENANCE_URL, autocommit=True) as conn:
        conn.execute(f'DROP DATABASE IF EXISTS "{_DB_NAME}" WITH (FORCE)')


def _upgrade(revision: str) -> None:
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", _config().get_db_url("psycopg"))
    previous_cwd = os.getcwd()
    os.chdir(BACKEND_ROOT.parent)
    try:
        command.upgrade(cfg, revision)
    finally:
        os.chdir(previous_cwd)


def _engine():
    return create_engine(_config().get_db_url("psycopg"))


def _persist_part_without_times(
    session: Session,
    run,
    specification,
    count: int,
) -> int:
    """Writes a part graph at the pre-``times`` schema revision.

    Uses table ``insert`` for ``part_operations`` so the ORM model does not
    emit the column before the migration adds it.
    """
    edges_id = SqlEdgesRepository(session).find_or_add(specification.edges)
    chroma_id = SqlChromaRepository(session).find_or_add(specification.chroma)
    film_id = (
        specification.film_id.value
        if specification.film_id is not None
        else None
    )
    format_id = SqlFormatRepository(session).find_or_add(specification.target)
    sheet_id = run.imposition.press_sheet.id.value
    row = PartRow(
        count=count,
        format_id=format_id,
        sheet_id=sheet_id,
        edges_id=edges_id,
        paper_type=specification.paper_type.value,
        paper_density=specification.paper_density.value,
        chroma_id=chroma_id,
        lamination=specification.lamination.name,
        film_id=film_id,
        die_cut=specification.die_cut,
    )
    session.add(row)
    session.flush()
    op_table = PartOperationRow.__table__
    for position, (operation, _times) in enumerate(run.operations.items()):
        kind = operation.__class__.__name__
        if kind == "Print":
            kind = "print"
        elif kind == "Laminate":
            kind = "laminate"
        elif kind == "Cut":
            kind = "cut"
        elif kind == "DieCut":
            kind = "die_cut"
        operation_id = session.execute(
            insert(op_table).values(
                part_id=row.id,
                position=position,
                kind=kind,
            ).returning(op_table.c.id),
        ).scalar_one()
        if kind == "print":
            assert hasattr(operation, "printer_id")
            session.add(
                PartPrintRow(
                    operation_id=operation_id,
                    printer_id=operation.printer_id.value,
                    operator_id=operation.operator_id.value,
                ),
            )
        elif kind == "laminate":
            session.add(
                PartLaminateRow(
                    operation_id=operation_id,
                    laminator_id=operation.laminator_id.value,
                    operator_id=operation.operator_id.value,
                ),
            )
        elif kind == "cut":
            session.add(
                PartCutRow(
                    operation_id=operation_id,
                    cutter_id=operation.cutter_id.value,
                    operator_id=operation.operator_id.value,
                ),
            )
    session.flush()
    return row.id


def _seed_saved_order(
    engine,
    *,
    page_needed: int,
) -> tuple[dict[str, int], int, int]:
    """Persists one worked order at ``_PREVIOUS`` revision.

    :return: expected times by operation kind, block part id, run part id.
    """
    run, _, _, _, ctx, spec = build_worked_run(page_needed=page_needed)
    expected_by_kind: dict[str, int] = {}
    for operation, operation_times in run.operations.items():
        name = operation.__class__.__name__
        if name == "Print":
            expected_by_kind["print"] = operation_times
        elif name == "Laminate":
            expected_by_kind["laminate"] = operation_times
        elif name == "Cut":
            expected_by_kind["cut"] = operation_times
        elif name == "DieCut":
            expected_by_kind["die_cut"] = operation_times

    session_local = sessionmaker(bind=engine)
    with session_local() as session:
        insert_catalogs_from_ctx(session, ctx)
        order_id = 1
        session.add(
            OrderRow(
                id=order_id,
                count=1,
                description="",
                created_at=TEST_ORDER_CREATED_AT,
            ),
        )
        session.flush()
        block_part_id = _persist_part_without_times(
            session,
            run,
            spec,
            WORKED_PAGE_COUNT,
        )
        run_part_id = _persist_part_without_times(session, run, spec, 0)
        session.add(
            OrderBlockRow(
                order_id=order_id,
                position=0,
                part_id=block_part_id,
            ),
        )
        session.add(
            PrintRunRow(
                order_id=order_id,
                id=0,
                position=0,
                part_id=run_part_id,
                required_count=page_needed,
            ),
        )
        session.commit()
    return expected_by_kind, block_part_id, run_part_id


def _times_for_part(connection, part_id: int) -> dict[str, int]:
    rows = connection.execute(
        text(
            """
            SELECT kind, times FROM part_operations
            WHERE part_id = :part_id
            ORDER BY position
            """
        ),
        {"part_id": part_id},
    ).all()
    return {row.kind: row.times for row in rows}


def test_upgrade_backfills_times_on_print_run_and_block_parts():
    """Print-run and block parts share the same backfilled operation counts."""
    page_needed = 2 * WORKED_PAGE_COUNT
    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        expected, block_part_id, run_part_id = _seed_saved_order(
            engine,
            page_needed=page_needed,
        )
        _upgrade(_HEAD)
        with engine.connect() as connection:
            run_times = _times_for_part(connection, run_part_id)
            block_times = _times_for_part(connection, block_part_id)
            assert run_times == expected
            assert block_times == expected
        engine.dispose()
    finally:
        _drop()


def test_missing_cutter_stops_upgrade():
    """Upgrade fails clearly when cut references a missing cutter."""
    import pytest

    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        _seed_saved_order(
            engine,
            page_needed=WORKED_PAGE_COUNT,
        )
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE part_cuts "
                    "DROP CONSTRAINT part_cuts_cutter_id_fkey",
                ),
            )
            connection.execute(text("UPDATE part_cuts SET cutter_id = 999"))
            connection.execute(text("DELETE FROM cutters"))
        with pytest.raises(Exception, match="part id="):
            _upgrade(_HEAD)
        with engine.connect() as connection:
            column = connection.execute(
                text(
                    """
                    SELECT is_nullable FROM information_schema.columns
                    WHERE table_name = 'part_operations'
                      AND column_name = 'times'
                    """
                ),
            ).scalar_one_or_none()
            assert column in (None, "YES")
        engine.dispose()
    finally:
        _drop()