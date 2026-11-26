"""FormatCatalog application service."""

import pytest

from backend.new_core.application_services.format.catalog import FormatCatalog
from backend.new_core.format import Format
from backend.new_core.format_repository import FormatNotFound


class _FakeFormatRepository:
    def __init__(self, rows: tuple[Format, ...]) -> None:
        self._rows = list(rows)

    def take_all(self) -> tuple[Format, ...]:
        return tuple(self._rows)

    def delete(self, format: Format) -> None:
        for index, row in enumerate(self._rows):
            if row == format:
                del self._rows[index]
                return
        raise FormatNotFound("delete", format)


def test_formats_returns_empty_tuple_when_catalog_empty():
    catalog = FormatCatalog(_FakeFormatRepository(()))

    assert catalog.formats() == ()


def test_formats_returns_all_rows_in_order_including_empty_name():
    unnamed = Format("", 100, 200)
    named = Format("A4", 297, 210)
    catalog = FormatCatalog(_FakeFormatRepository((unnamed, named)))

    assert catalog.formats() == (unnamed, named)


def test_delete_format_removes_matching_row():
    target = Format("A4", 297, 210)
    other = Format("A3", 420, 297)
    catalog = FormatCatalog(_FakeFormatRepository((target, other)))

    catalog.delete_format(target)

    assert catalog.formats() == (other,)


def test_delete_format_raises_format_not_found_when_missing():
    catalog = FormatCatalog(_FakeFormatRepository(()))
    missing = Format("A4", 297, 210)

    with pytest.raises(FormatNotFound):
        catalog.delete_format(missing)