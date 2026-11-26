"""Format value-catalog use cases."""

from __future__ import annotations

from backend.new_core.format import Format
from backend.new_core.format_repository import FormatRepository


__all__ = ["FormatCatalog"]


class FormatCatalog:
    """Loads and deletes format values."""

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

    def delete_format(self, format: Format) -> None:
        """Removes the catalog row matching this format value.

        :param format:

        :raises FormatNotFound: if there is no matching row.
        """
        self._formats.delete(format)