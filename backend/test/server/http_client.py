"""Shared dummy-DB FastAPI app and authenticated TestClient for HTTP tests."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.roles import ENGINEER
from backend.auth.tokens import create_access_token
from backend.auth.users import StoredUser
from backend.server import dependencies
from backend.server.app import create_app

__all__ = [
    "TEST_PASSWORD",
    "TEST_SECRET_PASSWORD",
    "TEST_PASSWORD_HASH",
    "TEST_SECRET_HASH",
    "TEST_AUTH_CONFIG",
    "InMemoryUserStore",
    "_DummyDatabase",
    "shared_http_app",
    "authenticated_client",
]

TEST_PASSWORD = "pass"
TEST_SECRET_PASSWORD = "secret"
# Argon2 once per process (~47 ms); tests reuse these hashes. Test-only, not production.
TEST_PASSWORD_HASH = hash_password(TEST_PASSWORD)
TEST_SECRET_HASH = hash_password(TEST_SECRET_PASSWORD)
TEST_AUTH_CONFIG = AuthConfig("unit-test-secret", "HS256", 60)

_shared_app: FastAPI | None = None


class _DummySession:
    """Dummy Session.
    """
    def close(self) -> None:
        """Handles close.
        """
        return None

    def commit(self) -> None:
        """Handles commit.
        """
        return None

    def rollback(self) -> None:
        """Handles rollback.
        """
        return None


class _DummyDatabase:
    """Dummy Database.
    """
    def __init__(self) -> None:
        """Initializes this instance.
        """
        self.session_factory = lambda: _DummySession()


class InMemoryUserStore:
    """In Memory User Store.
    """
    def __init__(self, users: dict[str, str] | None = None) -> None:
        """Initializes this instance.

        :param users: the users.
        """
        self._users = users or {}
        self._roles: dict[str, str] = {}

    def count(self) -> int:
        """Handles count.

        :return: the int result.
        """
        return len(self._users)

    def get_by_username(self, username: str) -> StoredUser | None:
        """Returns the by username.

        :param username: the username.

        :return: the StoredUser | None result.
        """
        stored = self._users.get(username)
        if stored is None:
            return None
        return StoredUser(
            username=username,
            password_hash=stored,
            role=self._roles.get(username, ENGINEER),
        )

    def add(
        self,
        username: str,
        password_hash: str,
        role: str = ENGINEER,
    ) -> None:
        """Adds a add.

        :param username: the username.
        :param password_hash: the password hash.
        :param role: stored role; defaults to engineer for two-arg callers.
        """
        self._users[username] = password_hash
        self._roles[username] = role


def shared_http_app() -> FastAPI:
    """Return the process-wide FastAPI app for dummy-DB HTTP tests.

    :return: the shared application built once; ``create_app`` is ~128 ms.
    """
    global _shared_app
    if _shared_app is None:
        _shared_app = create_app(TEST_AUTH_CONFIG, _DummyDatabase())
    return _shared_app


@contextmanager
def authenticated_client(
    overrides: Mapping[Any, Callable[[], Any]] | None = None,
    *,
    role: str = ENGINEER,
    username: str = "tester",
    password_hash: str = TEST_PASSWORD_HASH,
) -> Iterator[tuple[TestClient, dict[str, str]]]:
    """Yield a TestClient and bearer headers on the shared dummy-DB app.

    :param overrides: extra FastAPI dependency overrides, applied first.
    :param role: stored role for ``username``.
    :param username: bearer user added to an isolated in-memory store.
    :param password_hash: precomputed password hash for ``username``.

    :return: test client and ``Authorization`` headers.
    """
    app = shared_http_app()
    app.dependency_overrides.clear()
    try:
        if overrides:
            for key, factory in overrides.items():
                app.dependency_overrides[key] = factory
        store = InMemoryUserStore()
        store.add(username, password_hash, role)
        app.dependency_overrides[dependencies.get_user_store] = lambda: store
        app.dependency_overrides[dependencies.get_auth_config] = (
            lambda: TEST_AUTH_CONFIG
        )
        token = create_access_token(username, TEST_AUTH_CONFIG)
        headers = {"Authorization": f"Bearer {token}"}
        yield TestClient(app), headers
    finally:
        app.dependency_overrides.clear()
