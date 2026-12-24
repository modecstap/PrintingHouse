"""A whole-number percent and the factors derived from it."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from backend.new_core.errors import InvalidInput


__all__ = ["Percent"]


def _decimal_factor(factor: object) -> Decimal | None:
    # bool is a subclass of int; isinstance(True, int) would accept bool.
    if type(factor) in (int, float):  # pylint: disable=unidiomatic-typecheck
        return Decimal(factor)
    if isinstance(factor, Decimal):
        return factor
    return None


def _whole_number(amount: Decimal) -> int:
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True, slots=True)
class Percent:
    """Value Object. A whole-number percent of a price,
    and the factors derived from it.
    """

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the value is not a whole-number percent.
        """
        if type(self.value) is not int:  # pylint: disable=unidiomatic-typecheck
            raise InvalidInput(
                subject="Percent",
                reason=f"процент не целое число, процент={self.value!r}",
            )
        if self.value < 0:
            raise InvalidInput(
                subject="Percent",
                reason=f"процент меньше 0, процент={self.value}",
            )

    @classmethod
    def zero(cls) -> "Percent":
        """Returns a percent of zero.

        :return: the 'Percent' result.
        """
        return cls(0)

    def percent(self) -> Decimal:
        """Returns this percent as a fraction of one.

        :return: ``value / 100``.
        """
        return Decimal(self.value) / Decimal(100)

    def factor(self) -> Decimal:
        """Returns one plus this percent.

        :return: the Decimal result.
        """
        return Decimal(1) + self.percent()

    def compensation(self) -> Decimal:
        """Returns the gross-up that leaves this percent of the price.

        :return: the Decimal result.
        """
        return Decimal(100) / Decimal(self.value)

    def __add__(self, other: object) -> "Percent":
        """Adds another operand.

        :param other: another percent.

        :return: the Percent result.
        """
        if not isinstance(other, Percent):
            return NotImplemented
        return Percent(self.value + other.value)

    def __truediv__(self, divisor: object) -> "Percent":
        """Divides by a divisor.

        :param divisor: numeric divisor.

        :return: the Percent result.
        """
        decimal_divisor = _decimal_factor(divisor)
        if decimal_divisor is None:
            return NotImplemented
        return Percent(_whole_number(Decimal(self.value) / decimal_divisor))
