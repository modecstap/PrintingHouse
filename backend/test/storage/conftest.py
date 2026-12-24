"""PostgreSQL ``PH`` database setup for storage integration tests."""

from __future__ import annotations

import os
from pathlib import Path

import psycopg
import pytest
from sqlalchemy.orm import Session
from alembic import command
from alembic.config import Config
from sqlalchemy import text

from backend.storage.database import Database
from backend.storage.db_config import DBConfig
from backend.storage.schema import Base

__all__ = [
    "BACKEND_ROOT",
    "ALEMBIC_INI",
    "PH_CONFIG",
    "MAINTENANCE_URL",
    "ph_database",
    "db_session",
]

BACKEND_ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_INI = BACKEND_ROOT / "storage" / "alembic.ini"

PH_CONFIG = DBConfig(
    user="postgres",
    password="postgres",
    host="localhost",
    port=5432,
    db_name="PH",
)

MAINTENANCE_URL = "postgresql://postgres:postgres@localhost:5432/postgres"


def _recreate_ph_database() -> None:
    """Handles recreate ph database.
    """
    with psycopg.connect(MAINTENANCE_URL, autocommit=True) as conn:
        conn.execute('DROP DATABASE IF EXISTS "PH" WITH (FORCE)')
        conn.execute('CREATE DATABASE "PH"')


def _upgrade_head() -> None:
    """Handles upgrade head.
    """
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", PH_CONFIG.get_db_url("psycopg"))
    previous_cwd = os.getcwd()
    os.chdir(BACKEND_ROOT.parent)
    try:
        command.upgrade(cfg, "head")
    finally:
        os.chdir(previous_cwd)


_ID_SEQUENCES = (
    "order_id_seq",
    "printer_id_seq",
    "laminator_id_seq",
    "cutter_id_seq",
    "staple_binder_id_seq",
    "glue_binder_id_seq",
    "spiral_binder_id_seq",
    "press_operator_id_seq",
    "laminator_operator_id_seq",
    "cutter_operator_id_seq",
    "die_cutter_operator_id_seq",
    "staple_operator_id_seq",
    "glue_operator_id_seq",
    "spiral_operator_id_seq",
    "film_id_seq",
    "sheet_id_seq",
    "spring_id_seq",
    "staple_id_seq",
    "glue_id_seq",
)


def _restart_id_sequences(session: Session) -> None:
    """Restart application id sequences to 0.

    PostgreSQL ``nextval`` is not rolled back, so B1 isolation must reset
    these explicitly instead of relying on ``TRUNCATE``.

    :param session: database session.
    """
    for seq in _ID_SEQUENCES:
        session.execute(text(f"ALTER SEQUENCE {seq} RESTART WITH 0"))


def _truncate_all(session: Session) -> None:
    """Handles truncate all.

    :param session: database session.
    """
    names = ", ".join(
        f'"{table.name}"' for table in reversed(Base.metadata.sorted_tables)
    )
    session.execute(text(f"TRUNCATE {names} RESTART IDENTITY CASCADE"))
    _restart_id_sequences(session)
    session.commit()


@pytest.fixture(scope="session")
def ph_database() -> Database:
    """Drops ``PH``, migrates to head.

    :return: the Database result.
    """
    _recreate_ph_database()
    _upgrade_head()
    return Database(PH_CONFIG)


@pytest.fixture
def db_session(  # pylint: disable=redefined-outer-name
    ph_database: Database,
) -> Session:
    """Clean application tables before each test.

    TRUNCATE (not B1 rollback): these tests check that a commit is visible on
    another connection (``test_order_commit.py``, ``test_catalog_on_save.py``,
    HTTP ``get_db_session``).

    :param ph_database: the ph database.

    :return: the Session result.
    """
    session = ph_database.session_factory()
    try:
        _truncate_all(session)
        yield session
    finally:
        session.close()
