"""Self-service user registration."""

from __future__ import annotations

from dataclasses import dataclass

from backend.auth.config import AuthConfig
from backend.auth.errors import UsernameTaken
from backend.auth.passwords import hash_password
from backend.auth.roles import SALES_MANAGER, parse_user_role
from backend.auth.tokens import create_access_token
from backend.auth.users import UserStore


__all__ = [
    "RegisterCredentials",
    "register_user",
]


@dataclass(frozen=True)
class RegisterCredentials:  # pylint: disable=too-few-public-methods
    """Username and password for a new account."""

    username: str
    password: str


def register_user(
    credentials: RegisterCredentials,
    store: UserStore,
    config: AuthConfig,
    *,
    role: str = SALES_MANAGER,
) -> str:
    """Creates a user and returns an access token.

    :param credentials: chosen username and plain password.
    :param store: user persistence store.
    :param config: runtime configuration.
    :param role: stored role for the new user; must be a known role.

    :raises UsernameTaken: when ``credentials.username`` is already stored.

    :return: JWT access token for the new user.
    """
    if store.get_by_username(credentials.username) is not None:
        raise UsernameTaken(credentials.username)
    parse_user_role(role)
    store.add(
        credentials.username,
        hash_password(credentials.password),
        role,
    )
    return create_access_token(credentials.username, config)