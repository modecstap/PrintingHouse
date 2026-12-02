"""Password login."""

from __future__ import annotations

from dataclasses import dataclass

from backend.auth.config import AuthConfig
from backend.auth.errors import InvalidCredentials
from backend.auth.passwords import verify_password
from backend.auth.roles import parse_user_role
from backend.auth.tokens import create_access_token
from backend.auth.users import UserStore


__all__ = [
    "PasswordLogin",
    "login",
]

@dataclass(frozen=True)
class PasswordLogin:  # pylint: disable=too-few-public-methods
    """Username and password for authentication."""

    username: str
    password: str


def login(
    credentials: PasswordLogin,
    store: UserStore,
    config: AuthConfig,
) -> str:
    """Authenticates and returns an access token.

    :param credentials: username and password.
    :param store: user persistence store.
    :param config: runtime configuration.

    :raises InvalidCredentials: on unknown user or bad password.
    :raises UnknownRole: when the stored role is not a known role (see ``parse_user_role``).

    :return: the str result.
    """
    user = store.get_by_username(credentials.username)
    if user is None or not verify_password(
        credentials.password,
        user.password_hash,
    ):
        raise InvalidCredentials("Incorrect username or password")
    parse_user_role(user.role)
    return create_access_token(user.username, config)
