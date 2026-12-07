"""Tests for auth.test_login.py.
"""

import pytest

from backend.auth.config import AuthConfig
from backend.auth.errors import InvalidCredentials, UnknownRole
from backend.auth.roles import ENGINEER
from backend.auth.login import PasswordLogin, login
from backend.auth.passwords import hash_password
from backend.auth.tokens import decode_access_token


__all__ = [
    "test_login_ok",
    "test_login_bad_password",
    "test_login_unknown_role_after_valid_password",
]

class _FakeStore:
    """Fake Store.
    """
    def __init__(self, user: tuple[str, str] | None):
        """Initializes this instance.

        :param user: the user.
        """
        self._user = user

    def count(self) -> int:
        """Handles count.

        :return: the int result.
        """
        return 1 if self._user else 0

    def get_by_username(self, username: str):
        """Returns the by username.

        :param username: the username.

        :return: the computed value.
        """
        from backend.auth.users import StoredUser

        if self._user and self._user[0] == username:
            return StoredUser(
                username=username,
                password_hash=self._user[1],
                role=ENGINEER,
            )
        return None

    def add(self, username: str, password_hash: str, role: str) -> None:
        """Adds a add.

        :param username: the username.
        :param password_hash: the password hash.

        :raises AssertionError: when the operation fails.
        """
        raise AssertionError("not used")


def test_login_ok():
    """Handles test login ok.
    """
    cfg = AuthConfig("k", "HS256", 10)
    store = _FakeStore(("u", hash_password("p")))
    token = login(PasswordLogin("u", "p"), store, cfg)
    assert decode_access_token(token, cfg) == "u"


def test_login_bad_password():
    """Handles test login bad password.
    """
    cfg = AuthConfig("k", "HS256", 10)
    store = _FakeStore(("u", hash_password("p")))
    with pytest.raises(InvalidCredentials):
        login(PasswordLogin("u", "wrong"), store, cfg)


class _FakeStoreUnknownRole(_FakeStore):
    """User with a valid password but an unknown stored role."""

    def get_by_username(self, username: str):
        from backend.auth.users import StoredUser

        if self._user and self._user[0] == username:
            return StoredUser(
                username=username,
                password_hash=self._user[1],
                role="not-a-known-role",
            )
        return None


def test_login_unknown_role_after_valid_password():
    cfg = AuthConfig("k", "HS256", 10)
    store = _FakeStoreUnknownRole(("u", hash_password("p")))
    with pytest.raises(UnknownRole):
        login(PasswordLogin("u", "p"), store, cfg)
