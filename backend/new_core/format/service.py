"""Format value-catalog use cases."""

from __future__ import annotations

from backend.new_core.format.format import Format
from backend.new_core.format.repository import FormatRepository, FormatInUse


__all__ = ["FormatCatalog"]


class FormatCatalog:
    """Loads, creates, and deletes format values."""

    def __init__(self, formats: FormatRepository) -> None:
        """Remembers the format store.

        :param formats: the format repository.
        """
        self._formats = formats

    def formats(self) -> tuple[Format, ...]:
        """Returns every stored format row, including empty names.

        :return: the tuple[Format, ...] result.
        """
        return self._formats.all()

    def create_format(self, format: Format) -> None:
        """Inserts a new catalog row identified by its field values.

        :param format: the format value.

        :raises FormatTripleExists: if this triple is already stored.
        """
        self._formats.new(format)

    def delete_format(self, format: Format) -> None:
        """Removes the catalog row matching this format value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        :raises FormatInUse: if another row still references this format.
        """
        self._formats.delete(format)
