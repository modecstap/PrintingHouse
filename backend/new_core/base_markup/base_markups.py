"""Company-wide default markup percents."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.errors import InvalidInput
from backend.new_core.values import Percent


__all__ = ["BaseMarkups", "DEFAULT_BASE_MARKUPS"]


@dataclass(frozen=True, slots=True)
class BaseMarkups:
    """Frozen triple of non-negative integer markup percents for parts, binding, and extra work."""

    parts: Percent
    binding: Percent
    additional_work: Percent

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when a slot is not a ``Percent``.
        """
        reasons: list[str] = []
        for slot_name, value in (
            ("parts", self.parts),
            ("binding", self.binding),
            ("additional_work", self.additional_work),
        ):
            if not isinstance(value, Percent):
                reasons.append(
                    f"{slot_name} должен быть Percent, тип={type(value).__name__}"
                )
        if reasons:
            raise InvalidInput(subject="BaseMarkups", reason=reasons)


DEFAULT_BASE_MARKUPS = BaseMarkups(
    Percent(80),
    Percent(80),
    Percent(80),
)