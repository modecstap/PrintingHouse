"""Tests for backend.auth.roles."""

import pytest

from backend.auth import (
    ENGINEER,
    SALES_MANAGER,
    UNASSIGNED,
    UnknownRole,
    parse_user_role,
)

__all__ = [
    "test_parse_user_role_returns_known_roles",
    "test_parse_user_role_raises_unknown_role",
]


@pytest.mark.parametrize("role", [SALES_MANAGER, ENGINEER, UNASSIGNED])
def test_parse_user_role_returns_known_roles(role):
    assert parse_user_role(role) == role


@pytest.mark.parametrize("value", [None, "", "engeneer", "admin"])
def test_parse_user_role_raises_unknown_role(value):
    with pytest.raises(UnknownRole) as exc_info:
        parse_user_role(value)
    assert exc_info.value.value == value