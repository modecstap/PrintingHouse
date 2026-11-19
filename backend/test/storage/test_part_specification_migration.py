"""Upgrade of stored parts onto specification columns.

Race, performance and memory-limit tests are omitted: part checks are a pure
function with no shared mutable state, and the migration runs once in a single
Alembic process.
"""

from __future__ import annotations

import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

import psycopg

from backend.storage.db_config import DBConfig
from backend.test.storage.conftest import (
    ALEMBIC_INI,
    BACKEND_ROOT,
    MAINTENANCE_URL,
)


__all__ = [
    "test_two_prints_stop_upgrade_and_leave_print_chroma",
    "test_print_only_part_opens_as_dont_without_film",
    "test_dont_laminate_row_is_removed_on_upgrade",
]

_DB_NAME = "PH_part_spec_mig"
_PREVIOUS = "c2d5e8f91a07"
_HEAD = "b7e2c4a91d08"


def _config() -> DBConfig:
    """Handles config.

    :return: the DBConfig result.
    """
    return DBConfig(
        user="postgres",
        password="postgres",
        host="localhost",
        port=5432,
        db_name=_DB_NAME,
    )


def _recreate() -> None:
    """Handles recreate.
    """
    with psycopg.connect(MAINTENANCE_URL, autocommit=True) as conn:
        conn.execute(f'DROP DATABASE IF EXISTS "{_DB_NAME}" WITH (FORCE)')
        conn.execute(f'CREATE DATABASE "{_DB_NAME}"')


def _drop() -> None:
    """Handles drop.
    """
    with psycopg.connect(MAINTENANCE_URL, autocommit=True) as conn:
        conn.execute(f'DROP DATABASE IF EXISTS "{_DB_NAME}" WITH (FORCE)')


def _upgrade(revision: str) -> None:
    """Handles upgrade.

    :param revision: the revision.
    """
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", _config().get_db_url("psycopg"))
    previous_cwd = os.getcwd()
    os.chdir(BACKEND_ROOT.parent)
    try:
        command.upgrade(cfg, revision)
    finally:
        os.chdir(previous_cwd)


def _engine():
    """Handles engine.

    :return: the engine result.
    """
    return create_engine(_config().get_db_url("psycopg"))


def _insert_catalog(connection) -> None:
    """Handles insert catalog.

    :param connection: the connection.
    """
    connection.execute(
        text(
            """
            INSERT INTO printers
                (id, name, startup, cyan, magenta, yellow, black)
            VALUES (1, 'p', 0, 0, 0, 0, 0);
            INSERT INTO press_operators (id, name, salary_by_operation)
            VALUES (1, 'o', 0);
            INSERT INTO laminators (id, name, startup) VALUES (1, 'l', 0);
            INSERT INTO laminator_operators (id, name, salary_by_operation)
            VALUES (1, 'lo', 0);
            INSERT INTO films (name, price, density) VALUES ('f', 1, 77);
            INSERT INTO sheets (
                paper_density, paper_thickness, paper_name,
                paper_price_per_kilo, format_name, format_height, format_width
            ) VALUES (150, 1, 'offset', 10, 's', 300, 200);
            INSERT INTO edges (name, bleeds, spacing) VALUES ('', 0, 0);
            """
        )
    )


def _insert_part(connection) -> int:
    """Handles insert part.

    :param connection: the connection.

    :return: the int result.
    """
    part_id = connection.execute(
        text(
            """
            INSERT INTO parts (
                count, target_name, target_height, target_width,
                sheet_id, edges_id
            )
            VALUES (1, 't', 100, 100, 1, 1)
            RETURNING id
            """
        )
    ).scalar_one()
    return part_id


def _insert_print(connection, part_id: int, position: int) -> None:
    """Handles insert print.

    :param connection: the connection.
    :param part_id: id of the part.
    :param position: the position.
    """
    operation_id = connection.execute(
        text(
            """
            INSERT INTO part_operations (part_id, position, kind)
            VALUES (:part_id, :position, 'print')
            RETURNING id
            """
        ),
        {"part_id": part_id, "position": position},
    ).scalar_one()
    connection.execute(
        text(
            """
            INSERT INTO part_prints
                (operation_id, printer_id, operator_id, chroma_id)
            VALUES (:operation_id, 1, 1, 1)
            """
        ),
        {"operation_id": operation_id},
    )


def test_two_prints_stop_upgrade_and_leave_print_chroma():
    """Two prints stop upgrade and leave part_prints.chroma_id in place."""
    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        with engine.begin() as connection:
            _insert_catalog(connection)
            part_id = _insert_part(connection)
            _insert_print(connection, part_id, 0)
            _insert_print(connection, part_id, 1)
        with pytest.raises(Exception, match="печатей больше одной"):
            _upgrade(_HEAD)
        with engine.connect() as connection:
            columns = {
                column["name"]
                for column in inspect(connection).get_columns("part_prints")
            }
            assert "chroma_id" in columns
        engine.dispose()
    finally:
        _drop()


def test_print_only_part_opens_as_dont_without_film():
    """One print without laminate or die cut becomes DONT without film."""
    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        with engine.begin() as connection:
            _insert_catalog(connection)
            part_id = _insert_part(connection)
            _insert_print(connection, part_id, 0)
        _upgrade(_HEAD)
        with engine.connect() as connection:
            row = connection.execute(
                text(
                    """
                    SELECT paper_type, paper_density, chroma_id,
                           lamination, film_id, die_cut
                    FROM parts WHERE id = :part_id
                    """
                ),
                {"part_id": part_id},
            ).one()
            assert row.paper_type == "offset"
            assert row.paper_density == 150
            assert row.chroma_id == 1
            assert row.lamination == "DONT"
            assert row.film_id is None
            assert row.die_cut is False
        engine.dispose()
    finally:
        _drop()


def test_dont_laminate_row_is_removed_on_upgrade():
    """One DONT laminate is copied as DONT and the operation is deleted."""
    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        with engine.begin() as connection:
            _insert_catalog(connection)
            part_id = _insert_part(connection)
            _insert_print(connection, part_id, 0)
            operation_id = connection.execute(
                text(
                    """
                    INSERT INTO part_operations (part_id, position, kind)
                    VALUES (:part_id, 1, 'laminate')
                    RETURNING id
                    """
                ),
                {"part_id": part_id},
            ).scalar_one()
            connection.execute(
                text(
                    """
                    INSERT INTO part_laminates (
                        operation_id, laminator_id, operator_id,
                        lamination, film_id
                    )
                    VALUES (:operation_id, 1, 1, 'DONT', 1)
                    """
                ),
                {"operation_id": operation_id},
            )
        _upgrade(_HEAD)
        with engine.connect() as connection:
            kinds = connection.execute(
                text(
                    """
                    SELECT kind FROM part_operations
                    WHERE part_id = :part_id
                    """
                ),
                {"part_id": part_id},
            ).scalars().all()
            assert kinds == ["print"]
            lamination = connection.execute(
                text(
                    "SELECT lamination FROM parts WHERE id = :part_id"
                ),
                {"part_id": part_id},
            ).scalar_one()
            assert lamination == "DONT"
        engine.dispose()
    finally:
        _drop()
