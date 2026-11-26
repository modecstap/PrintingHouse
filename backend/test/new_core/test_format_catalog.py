"""FormatCatalog application service."""

import pytest

from backend.new_core.application_services.format.catalog import FormatCatalog
from backend.new_core.format import Format
from backend.new_core.format_repository import FormatNotFound, FormatTripleExists


class _FakeFormatRepository:
    def __init__(self, rows: tuple[Format, ...]) -> None:
        self._rows = list(rows)
        self._next_id = 1

    def take_all(self) -> tuple[Format, ...]:
        return tuple(self._rows)

    def row_id_matching(self, format: Format) -> int | None:
        for index, row in enumerate(self._rows):
            if row == format:
                return index + 1
        return None

    def add(self, format: Format) -> int:
        assigned_id = self._next_id
        self._next_id += 1
        self._rows.append(format)
        return assigned_id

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


def test_create_format_appends_row_and_returns_assigned_id():
    catalog = FormatCatalog(_FakeFormatRepository(()))
    new_format = Format("A4", 297, 210)

    new_id = catalog.create_format(new_format)

    assert new_id == 1
    assert catalog.formats() == (new_format,)


def test_create_format_raises_format_triple_exists_when_duplicate():
    existing = Format("A4", 297, 210)
    catalog = FormatCatalog(_FakeFormatRepository((existing,)))

    with pytest.raises(FormatTripleExists):
        catalog.create_format(Format("A4", 297, 210))