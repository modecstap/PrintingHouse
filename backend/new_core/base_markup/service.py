"""Use cases for loading and saving company-wide base markups."""

from __future__ import annotations

from backend.new_core.base_markup.base_markups import (
    DEFAULT_BASE_MARKUPS,
    BaseMarkups,
)
from backend.new_core.base_markup.repository import BaseMarkupRepository


__all__ = ["BaseMarkupService"]


class BaseMarkupService:
    """Reads base markups with a default fallback; persists updates."""

    def __init__(self, repository: BaseMarkupRepository) -> None:
        """Remembers the markup store.

        :param repository: the persistence port.
        """
        self._repository = repository

    def load(self) -> BaseMarkups:
        """Returns stored markups, or the built-in default when nothing is saved.

        This is a read-only query; it does not write through to storage.

        :return: the effective ``BaseMarkups`` triple.
        """
        stored = self._repository.load()
        if stored is None:
            return DEFAULT_BASE_MARKUPS
        return stored

    def save(self, markups: BaseMarkups) -> None:
        """Persists the markup triple, creating or replacing the singleton row.

        :param markups: the values to store.
        """
        self._repository.save(markups)