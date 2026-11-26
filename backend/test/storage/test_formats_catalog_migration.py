"""Upgrade extracts sheet and part format triples into the formats catalog."""

from __future__ import annotations

import os

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

import psycopg

from backend.new_core.format import Format
from backend.storage.db_config import DBConfig
from backend.storage.format.format_repository import SqlFormatRepository
from backend.test.storage.conftest import (
    ALEMBIC_INI,
    BACKEND_ROOT,
    MAINTENANCE_URL,
)


__all__ = [
    "test_formats_catalog_upgrade_dedupes_and_drops_inline_columns",
]

_DB_NAME = "PH_formats_catalog_mig"
_PREVIOUS = "e2f8b4c61a05"
_HEAD = "a8d2e5f71c09"

_SHARED = Format("shared", 300, 200)
_OTHER = Format("other", 100, 100)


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


def _insert_pre_migration(connection) -> None:
    """Sheet format matches one part target; a second part uses another triple."""
    connection.execute(
        text(
            """
            INSERT INTO chroma (name, cyan, magenta, yellow, black)
            VALUES ('4+0', 100, 100, 100, 100);
            INSERT INTO edges (name, bleeds, spacing) VALUES ('', 0, 0);
            INSERT INTO sheets (
                paper_density, paper_thickness, paper_name,
                paper_price_per_kilo, format_name, format_height, format_width
            ) VALUES (150, 1, 'offset', 10, 'shared', 300, 200);
            INSERT INTO parts (
                count, target_name, target_height, target_width,
                sheet_id, edges_id, paper_type, paper_density,
                chroma_id, lamination, film_id, die_cut
            ) VALUES
                (1, 'shared', 300, 200, 1, 1, 'offset', 150, 1, 'DONT', NULL, false),
                (1, 'other', 100, 100, 1, 1, 'offset', 150, 1, 'DONT', NULL, false);
            """
        )
    )


def test_formats_catalog_upgrade_dedupes_and_drops_inline_columns():
    """Distinct triples become catalog rows; identical triples share one id."""
    _recreate()
    try:
        _upgrade(_PREVIOUS)
        engine = _engine()
        with engine.begin() as connection:
            _insert_pre_migration(connection)
        _upgrade(_HEAD)
        with engine.connect() as connection:
            sheet_columns = {
                column["name"] for column in inspect(connection).get_columns("sheets")
            }
            part_columns = {
                column["name"] for column in inspect(connection).get_columns("parts")
            }
            assert "format_id" in sheet_columns
            assert "format_name" not in sheet_columns
            assert "format_id" in part_columns
            assert "target_name" not in part_columns

            format_count = connection.execute(
                text("SELECT COUNT(*) FROM formats"),
            ).scalar_one()
            assert format_count == 2

            shared_format_id = connection.execute(
                text("SELECT format_id FROM sheets WHERE id = 1"),
            ).scalar_one()
            part_rows = connection.execute(
                text("SELECT id, format_id FROM parts ORDER BY id"),
            ).all()
            assert len(part_rows) == 2
            assert part_rows[0].format_id == shared_format_id
            assert part_rows[1].format_id != shared_format_id

        factory = sessionmaker(bind=engine)
        with factory() as session:
            repo = SqlFormatRepository(session)
            assert repo.take_all() == (_SHARED, _OTHER)
            assert repo.format_from_row_id(part_rows[0].format_id) == _SHARED
            assert repo.format_from_row_id(part_rows[1].format_id) == _OTHER
        engine.dispose()
    finally:
        _drop()