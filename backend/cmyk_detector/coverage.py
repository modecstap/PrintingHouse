"""Cyan, magenta, yellow, and black coverage as percents."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.values import Percent


__all__ = [
    "CmykCoverage",
]


@dataclass(frozen=True, slots=True)
class CmykCoverage:
    """Value Object. Mean cyan, magenta, yellow, and black coverage,
    as percents 0–100.
    """

    cyan: Percent
    magenta: Percent
    yellow: Percent
    black: Percent

    @classmethod
    def zero(cls) -> CmykCoverage:
        """Returns coverage whose four channels are zero.

        :return: the 'CmykCoverage' result.
        """
        return cls(
            cyan=Percent.zero(),
            magenta=Percent.zero(),
            yellow=Percent.zero(),
            black=Percent.zero(),
        )

    def __add__(
        self, other: object
    ) -> CmykCoverage | type[NotImplemented]:
        """Adds another operand.

        :param other: another coverage.

        :return: the 'CmykCoverage | type[NotImplemented]' result.
        """
        if isinstance(other, CmykCoverage):
            return CmykCoverage(
                cyan=self.cyan + other.cyan,
                magenta=self.magenta + other.magenta,
                yellow=self.yellow + other.yellow,
                black=self.black + other.black,
            )
        return NotImplemented

    def __truediv__(
        self, other: object
    ) -> CmykCoverage | type[NotImplemented]:
        """Divides by a divisor.

        :param other: numeric divisor.

        :return: the 'CmykCoverage | type[NotImplemented]' result.
        """
        if isinstance(other, (int, float)):
            return CmykCoverage(
                cyan=self.cyan / other,
                magenta=self.magenta / other,
                yellow=self.yellow / other,
                black=self.black / other,
            )
        return NotImplemented
