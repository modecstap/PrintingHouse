"""Chroma value-catalog use cases."""

from __future__ import annotations

from backend.new_core.chroma.chroma import Chroma
from backend.new_core.chroma.repository import ChromaRepository, ChromaInUse


__all__ = ["ChromaCatalog"]


class ChromaCatalog:
    """Loads, creates, and deletes chroma values."""

    def __init__(self, chroma: ChromaRepository) -> None:
        """Remembers the chroma store.

        :param chroma: the chroma repository.
        """
        self._chroma = chroma

    def chroma_rows(self) -> tuple[Chroma, ...]:
        """Returns every stored chroma row with a non-empty name.

        :return: the tuple[Chroma, ...] result.
        """
        return tuple(
            row
            for row in self._chroma.all()
            if row.name != ""
        )

    def create_chroma(self, chroma: Chroma) -> None:
        """Inserts a new catalog row identified by its field values.

        :param chroma: the chroma value.

        :raises ChromaAlreadyExists: if this tuple is already stored.
        """
        self._chroma.new(chroma)

    def delete_chroma(self, chroma: Chroma) -> None:
        """Removes the catalog row matching this chroma value.

        :param chroma:

        :raises ChromaNotFound: if there is no matching row.
        :raises ChromaInUse: if another row still references this chroma.
        """
        self._chroma.delete(chroma)
