"""Company-wide default markup percents."""

from __future__ import annotations

from dataclasses import dataclass

from backend.new_core.values.percent import Percent


__all__ = ["BaseMarkups", "DEFAULT_BASE_MARKUPS"]


@dataclass(frozen=True, slots=True)
class BaseMarkups:
    """Frozen triple of signed-integer markup percents for parts, binding, and extra work."""

    parts: Percent
    binding: Percent
    additional_work: Percent


DEFAULT_BASE_MARKUPS = BaseMarkups(
    Percent(80),
    Percent(80),
    Percent(80),
)