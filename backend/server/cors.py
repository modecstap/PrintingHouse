"""Parsing of CORS allow-origins from environment."""

from __future__ import annotations

__all__ = [
    "parse_cors_allow_origins",
]


def parse_cors_allow_origins(raw: str | None) -> list[str]:
    """Splits a comma-separated CORS allow-origins string into a list.

    :param raw: value of ``CORS_ALLOW_ORIGINS``, or ``None`` when unset.

    :return: trimmed non-empty origins; empty when *raw* is missing or blank.
    """
    if raw is None or not raw.strip():
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]