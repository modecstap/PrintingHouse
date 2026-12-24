"""Shared TestClient fixtures for HTTP tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.tokens import create_access_token
from backend.test.server.http_client import (
    TEST_AUTH_CONFIG,
    TEST_PASSWORD_HASH,
    InMemoryUserStore,
    _DummyDatabase,
    shared_http_app,
)
from backend.test.storage.conftest import db_session, ph_database

__all__ = [
    "InMemoryUserStore",
    "_DummyDatabase",
    "auth_config",
    "user_store",
    "api_client",
    "bearer_token",
    "auth_headers",
    "db_session",
    "ph_database",
]


@pytest.fixture(scope="session", autouse=True)
def _warm_shared_http_app() -> None:
    """Build the shared dummy-DB app once so the first HTTP test is not billed ~128 ms."""
    shared_http_app()


@pytest.fixture
def auth_config() -> AuthConfig:
    """Handles auth config.

    :return: the AuthConfig result.
    """
    return TEST_AUTH_CONFIG


@pytest.fixture
def user_store() -> InMemoryUserStore:
    """Handles user store.

    :return: the InMemoryUserStore result.
    """
    return InMemoryUserStore({"tester": TEST_PASSWORD_HASH})


@pytest.fixture
def api_client(auth_config, user_store):
    """Handles api client.

    :param auth_config: the auth config.
    :param user_store: the user store.
    """
    app = shared_http_app()

    from backend.server import dependencies

    app.dependency_overrides[dependencies.get_user_store] = lambda: user_store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: auth_config
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def bearer_token(auth_config) -> str:
    """Handles bearer token.

    :param auth_config: the auth config.

    :return: the str result.
    """
    return create_access_token("tester", auth_config)


@pytest.fixture
def auth_headers(bearer_token) -> dict[str, str]:
    """Handles auth headers.

    :param bearer_token: the bearer token.

    :return: the dict[str, str] result.
    """
    return {"Authorization": f"Bearer {bearer_token}"}
