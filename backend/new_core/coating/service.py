"""Coating value-catalog use cases."""

from __future__ import annotations

from backend.new_core.coating.coating import Coating
from backend.new_core.coating.repository import CoatingRepository


__all__ = ["CoatingCatalog"]


class CoatingCatalog:
    """Loads, creates, and deletes coating values."""

    def __init__(self, coatings: CoatingRepository) -> None:
        """Remembers the coating store.

        :param coatings: the coating repository.
        """
        self._coatings = coatings

    def coatings(self) -> tuple[Coating, ...]:
        """Returns every stored coating row.

        :return: the tuple[Coating, ...] result.
        """
        return self._coatings.all()

    def create_coating(self, coating: Coating) -> None:
        """Inserts a new catalog row identified by its name.

        :param coating: the coating value.

        :raises CoatingAlreadyExists: if this name is already stored.
        """
        self._coatings.new(coating)

    def delete_coating(self, coating: Coating) -> None:
        """Removes the catalog row matching this coating value.

        :param coating:

        :raises CoatingNotFound: if there is no matching row.
        :raises CoatingInUse: if a film still references this coating.
        """
        self._coatings.delete(coating)