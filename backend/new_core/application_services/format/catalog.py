"""Format value-catalog use cases."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.format_repository import (
    FormatRepository,
    FormatTripleExists,
)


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
        return self._formats.take_all()

    def create_format(self, format: Format) -> int:
        """Inserts a new catalog row; the store assigns the table id.

        :param format: the format value.

        :raises FormatTripleExists: if this triple is already stored.

        :return: the assigned ``formats.id``.
        """
        existing_id = self._formats.row_id_matching(format)
        if existing_id is not None:
            raise FormatTripleExists(format)
        return self._formats.add(format)

    def delete_format(self, format: Format) -> None:
        """Removes the catalog row matching this format value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        """
        self._formats.delete(format)