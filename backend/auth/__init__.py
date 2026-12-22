"""Authentication: hashing, JWT, login, and admin seed."""

from backend.auth.config import AuthConfig
from backend.auth.current_user import username_from_token
from backend.auth.errors import (
    AdminSeedConfigError,
    CredentialsError,
    InvalidCredentials,
    MissingJwtSecret,
    UnknownRole,
    UsernameTaken,
)
from backend.auth.roles import (
    ENGINEER,
    KNOWN_ROLES,
    SALES_MANAGER,
    UNASSIGNED,
    parse_user_role,
)
from backend.auth.login import login
from backend.auth.register import register_user
from backend.auth.seed import seed_admin_if_empty
from backend.auth.users import StoredUser, UserStore

__all__ = [
    "AdminSeedConfigError",
    "AuthConfig",
    "CredentialsError",
    "ENGINEER",
    "InvalidCredentials",
    "KNOWN_ROLES",
    "MissingJwtSecret",
    "SALES_MANAGER",
    "UNASSIGNED",
    "StoredUser",
    "UnknownRole",
    "UsernameTaken",
    "UserStore",
    "login",
    "register_user",
    "parse_user_role",
    "seed_admin_if_empty",
    "username_from_token",
]
