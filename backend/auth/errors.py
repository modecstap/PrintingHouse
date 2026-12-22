"""Auth configuration and credential errors."""


__all__ = [
    "MissingJwtSecret",
    "AdminSeedConfigError",
    "InvalidCredentials",
    "CredentialsError",
    "UnknownRole",
    "UsernameTaken",
]

class MissingJwtSecret(Exception):
    """Reports that ``JWT_SECRET_KEY`` is missing or empty."""


class AdminSeedConfigError(Exception):
    """Reports that admin seed env is missing while the users table is empty."""


class InvalidCredentials(Exception):
    """Reports a failed login without distinguishing unknown user."""


class CredentialsError(Exception):
    """Reports an invalid or expired bearer token."""


class UnknownRole(Exception):
    """Reports a user role that is not ``sales-manager``, ``engineer``, or ``unassigned``."""

    def __init__(self, value: str | None) -> None:
        self.value = value
        super().__init__(f"unknown user role: {value!r}")


class UsernameTaken(Exception):
    """Reports that the username is already stored."""
