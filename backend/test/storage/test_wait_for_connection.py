"""Database bootstrap wait loop against local ``PH`` and classified retries."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import pytest

from backend.storage.database import Database, DatabaseConfigError
from backend.storage.db_config import DBConfig
from backend.test.storage.conftest import PH_CONFIG


__all__ = [
    "test_wait_for_connection_succeeds_on_ph",
    "test_wait_for_connection_retries_without_sqlstate",
    "test_wait_for_connection_fail_fast_invalid_password",
    "test_database_config_error_message_safe",
]

_UNIT_CONFIG = DBConfig(
    user="u",
    password="secret",
    host="localhost",
    port=5432,
    db_name="test",
)


def test_wait_for_connection_succeeds_on_ph():
    """``wait_for_connection`` completes when Postgres accepts ``SELECT 1``."""
    asyncio.run(Database(PH_CONFIG).wait_for_connection())


def test_wait_for_connection_retries_without_sqlstate():
    """Connection errors without ``sqlstate`` sleep once then succeed."""
    database = Database(_UNIT_CONFIG)
    attempts = {"count": 0}

    def ping() -> None:
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise ConnectionRefusedError(111, "Connection refused")

    database._ping = ping  # type: ignore[method-assign]

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        asyncio.run(database.wait_for_connection())

    assert attempts["count"] == 2
    assert slept == [1]


def test_wait_for_connection_fail_fast_invalid_password():
    """Wrong credentials raise ``DatabaseConfigError`` without sleeping."""
    database = Database(
        DBConfig(
            user=PH_CONFIG.user,
            password="not-the-postgres-password",
            host=PH_CONFIG.host,
            port=PH_CONFIG.port,
            db_name=PH_CONFIG.db_name,
        )
    )

    dispose_calls: list[bool] = []
    real_dispose = database.engine.dispose

    def tracking_dispose() -> None:
        dispose_calls.append(True)
        real_dispose()

    database.engine.dispose = tracking_dispose  # type: ignore[method-assign]

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        with pytest.raises(DatabaseConfigError):
            asyncio.run(database.wait_for_connection())

    assert dispose_calls == [True]
    assert slept == []


def test_database_config_error_message_safe():
    """``DatabaseConfigError`` names configuration rejection without URL or password."""
    database = Database(
        DBConfig(
            user=PH_CONFIG.user,
            password=PH_CONFIG.password,
            host=PH_CONFIG.host,
            port=PH_CONFIG.port,
            db_name="ph_wait_for_connection_missing_db",
        )
    )

    async def fake_sleep(seconds: float) -> None:
        raise AssertionError("should not sleep")

    with patch("backend.storage.database.asyncio.sleep", new=fake_sleep):
        with pytest.raises(DatabaseConfigError) as raised:
            asyncio.run(database.wait_for_connection())

    message = str(raised.value)
    assert "database configuration rejected" in message
    assert "postgres://" not in message
    assert PH_CONFIG.password not in message