"""Parse user decimal strings that may use a comma separator."""

import re
from decimal import Decimal

__all__ = ["decimal_from_amount_str"]

_AMOUNT_PATTERN = re.compile(r"^-?\d+([.,]\d+)?$")


def decimal_from_amount_str(value: str) -> Decimal:
    """Parses a decimal amount string (dot or comma separator).

    :param value: trimmed or untrimmed user input.

    :raises ValueError: when the string is not a single optional sign, digits,
        and one decimal separator.
    """
    trimmed = value.strip()
    if _AMOUNT_PATTERN.fullmatch(trimmed) is None:
        msg = f"недопустимый формат суммы: {value!r}"
        raise ValueError(msg)
    return Decimal(trimmed.replace(",", "."))