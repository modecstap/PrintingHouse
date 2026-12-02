"""Known user roles and parsing."""

from backend.auth.errors import UnknownRole

SALES_MANAGER = "sales-manager"
ENGINEER = "engineer"
KNOWN_ROLES = frozenset({SALES_MANAGER, ENGINEER})

__all__ = [
    "ENGINEER",
    "KNOWN_ROLES",
    "SALES_MANAGER",
    "parse_user_role",
]


def parse_user_role(value: str | None) -> str:
    """Return ``value`` when it is a known role.

    :param value: Raw role from storage; may be missing or blank.
    :raises UnknownRole: When ``value`` is not exactly ``sales-manager`` or ``engineer``.
    :return: The same string as ``value`` when it is known.
    """
    if value in KNOWN_ROLES:
        return value
    raise UnknownRole(value)