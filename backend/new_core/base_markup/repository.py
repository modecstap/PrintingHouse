"""Base markup persistence contract."""

from __future__ import annotations

from typing import Protocol

from backend.new_core.base_markup.base_markups import BaseMarkups


__all__ = ["BaseMarkupRepository"]


class BaseMarkupRepository(Protocol):
    """Singleton store for the company-wide base markup triple."""

    def load(self) -> BaseMarkups | None:
        """Returns the stored triple, or ``None`` when nothing is saved yet.

        :return: the stored ``BaseMarkups``, or ``None``.
        """

    def save(self, markups: BaseMarkups) -> None:
        """Inserts or replaces the singleton markup triple.

        :param markups: the values to persist.
        """