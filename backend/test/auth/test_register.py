"""Tests for auth.register."""

import pytest

from backend.auth.config import AuthConfig
from backend.auth.errors import UsernameTaken
from backend.auth.passwords import hash_password, verify_password
from backend.auth.roles import SALES_MANAGER, UNASSIGNED
from backend.auth.register import RegisterCredentials, register_user


__all__ = [
    "test_register_user_returns_token",
    "test_register_user_persists_hashed_password",
    "test_register_user_raises_when_username_taken",
]


class _InMemoryStore:
    """Minimal store for registration tests."""

    def __init__(self) -> None:
        """Initializes this instance."""
        self._users: dict[str, tuple[str, str]] = {}

    def count(self) -> int:
        """Returns how many users exist."""
        return len(self._users)

    def get_by_username(self, username: str):
        """Returns stored user or ``None``."""
        from backend.auth.users import StoredUser

        row = self._users.get(username)
        if row is None:
            return None
        password_hash, role = row
        return StoredUser(
            username=username,
            password_hash=password_hash,
            role=role,
        )

    def add(self, username: str, password_hash: str, role: str) -> None:
        """Persists a user."""
        self._users[username] = (password_hash, role)


def test_register_user_returns_token():
    """register_user returns a non-empty JWT."""
    cfg = AuthConfig("k", "HS256", 10)
    store = _InMemoryStore()
    token = register_user(RegisterCredentials("alice", "secret"), store, cfg)
    assert isinstance(token, str) and token


def test_register_user_persists_hashed_password():
    """New user is stored with unassigned role and verified password hash."""
    cfg = AuthConfig("k", "HS256", 10)
    store = _InMemoryStore()
    register_user(RegisterCredentials("bob", "p1"), store, cfg)
    user = store.get_by_username("bob")
    assert user is not None
    assert user.role == UNASSIGNED
    assert verify_password("p1", user.password_hash)
    assert not verify_password("wrong", user.password_hash)


def test_register_user_raises_when_username_taken():
    """Second registration with the same username raises UsernameTaken."""
    cfg = AuthConfig("k", "HS256", 10)
    store = _InMemoryStore()
    store.add("taken", hash_password("x"), SALES_MANAGER)
    with pytest.raises(UsernameTaken):
        register_user(RegisterCredentials("taken", "y"), store, cfg)