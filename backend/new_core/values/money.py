"""Code for new_core.values.money.py.
"""

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from backend.new_core.errors import InvalidPriceException


__all__ = ["Money", "decimal_from_amount_str"]

_AMOUNT_PATTERN = re.compile(r"^-?\d+([.,]\d+)?$")

_INVALID_AMOUNT_MSG = (
    "создание цены: сумма {amount!r} должна быть неотрицательным Decimal"
)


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


def _decimal_factor(factor: object) -> Decimal | None:
    # bool is a subclass of int; isinstance(True, int) would accept bool.
    """Handles decimal factor.

    :param factor: the factor.

    :return: the Decimal | None result.
    """
    if type(factor) in (int, float):  # pylint: disable=unidiomatic-typecheck
        return Decimal(factor)
    if isinstance(factor, Decimal):
        return factor
    return None


def _coerce_amount(amount: object) -> Decimal:
    """Converts a constructor argument to Decimal.

    :param amount: int, float, Decimal, str (comma or dot), or other
        ``Decimal``-compatible value.

    :raises InvalidPriceException: when coercion fails or amount is negative.
    """
    try:
        if isinstance(amount, str):
            decimal_amount = decimal_from_amount_str(amount)
        else:
            decimal_amount = Decimal(amount)  # type: ignore[arg-type]
    except (InvalidOperation, TypeError, ValueError):
        raise InvalidPriceException(
            _INVALID_AMOUNT_MSG.format(amount=amount)
        ) from None
    if decimal_amount < 0:
        raise InvalidPriceException(
            _INVALID_AMOUNT_MSG.format(amount=amount)
        )
    return decimal_amount


class Money:
    """Non-negative monetary amount with cent quantization."""
    __slots__ = ("_amount",)

    def __init__(self, amount: object) -> None:
        """Stores a non-negative amount.

        :param amount: value accepted by ``Decimal(...)``, or a string with dot
            or comma as the decimal separator.

        :raises InvalidPriceException: if coercion fails or amount is negative.
        """
        quantized = _coerce_amount(amount).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
        object.__setattr__(self, "_amount", quantized)

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError(
            f"attribute {name!r} of {type(self).__name__!r} objects is not writable"
        )

    @property
    def amount(self) -> Decimal:
        """Quantized non-negative amount in currency units."""
        return self._amount

    @classmethod
    def zero(cls) -> "Money":
        """Handles zero.

        :return: the 'Money' result.
        """
        return Money(Decimal(0))

    def __eq__(self, other: object) -> bool:
        """Compares equality with another value.

        :param other: the other.

        :return: the bool result.
        """
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount

    def __add__(self, other: object) -> "Money":
        """Adds another operand.

        :param other: the other.

        :return: the 'Money' result.
        """
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.amount + other.amount)

    def __mul__(self, factor: object) -> "Money":
        """Multiplies by a factor.

        :param factor: the factor.

        :return: the 'Money' result.
        """
        decimal_factor = _decimal_factor(factor)
        if decimal_factor is None:
            return NotImplemented
        return Money(self.amount * decimal_factor)

    def __truediv__(self, divisor: object) -> "Money":
        """Divides by a divisor.

        :param divisor: the divisor.

        :return: the 'Money' result.
        """
        decimal_divisor = _decimal_factor(divisor)
        if decimal_divisor is None:
            return NotImplemented
        return Money(self.amount / decimal_divisor)