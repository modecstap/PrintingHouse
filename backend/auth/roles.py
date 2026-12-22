"""Known user roles and parsing."""

from backend.auth.errors import UnknownRole

SALES_MANAGER = "sales-manager"
ENGINEER = "engineer"
UNASSIGNED = "unassigned"
KNOWN_ROLES = frozenset({SALES_MANAGER, ENGINEER, UNASSIGNED})

__all__ = [
    "ENGINEER",
    "KNOWN_ROLES",
    "SALES_MANAGER",
    "UNASSIGNED",
    "parse_user_role",
]


def parse_user_role(value: str | None) -> str:
    """Return ``value`` when it is a known role.

    :param value: Raw role from storage; may be missing or blank.
    :raises UnknownRole: When ``value`` is not a known role (``sales-manager``, ``engineer``, or ``unassigned``).
    :return: The same string as ``value`` when it is known.
    """
    if value in KNOWN_ROLES:
        return value
    raise UnknownRole(value)