"""FormatCatalog application service."""

import pytest

from backend.new_core.application_services.format.catalog import FormatCatalog
from backend.new_core.format import Format
from backend.new_core.format_repository import FormatNotFound, FormatTripleExists
from backend.test.new_core.in_memory_repositories import InMemoryFormatRepository


def test_formats_returns_empty_tuple_when_catalog_empty():
    catalog = FormatCatalog(InMemoryFormatRepository(()))

    assert catalog.formats() == ()


def test_formats_returns_all_rows_in_order_including_empty_name():
    unnamed = Format("", 100, 200)
    named = Format("A4", 297, 210)
    catalog = FormatCatalog(InMemoryFormatRepository((unnamed, named)))

    assert catalog.formats() == (unnamed, named)


def test_delete_format_removes_matching_row():
    target = Format("A4", 297, 210)
    other = Format("A3", 420, 297)
    catalog = FormatCatalog(InMemoryFormatRepository((target, other)))

    catalog.delete_format(target)

    assert catalog.formats() == (other,)


def test_delete_format_raises_format_not_found_when_missing():
    catalog = FormatCatalog(InMemoryFormatRepository(()))
    missing = Format("A4", 297, 210)

    with pytest.raises(FormatNotFound):
        catalog.delete_format(missing)


def test_create_format_appends_row():
    catalog = FormatCatalog(InMemoryFormatRepository(()))
    new_format = Format("A4", 297, 210)

    catalog.create_format(new_format)

    assert catalog.formats() == (new_format,)


def test_create_format_raises_format_triple_exists_when_duplicate():
    existing = Format("A4", 297, 210)
    catalog = FormatCatalog(InMemoryFormatRepository((existing,)))

    with pytest.raises(FormatTripleExists):
        catalog.create_format(Format("A4", 297, 210))