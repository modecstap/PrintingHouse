"""EdgesCatalog application service."""

import pytest

from backend.new_core.edges import (
    Edges,
    EdgesCatalog,
    EdgesNotFound,
    EdgesTripleExists,
)
from backend.new_core.errors import InvalidInput
from backend.test.new_core.in_memory_repositories import InMemoryEdgesRepository


def test_edges_rows_returns_empty_tuple_when_catalog_empty():
    catalog = EdgesCatalog(InMemoryEdgesRepository(()))

    assert catalog.edges_rows() == ()


def test_edges_rejects_empty_name():
    with pytest.raises(InvalidInput, match=r"^Edges: название не задано$"):
        Edges("", 0, 0)


def test_delete_edges_removes_matching_row():
    target = Edges("std", 2, 5)
    other = Edges("wide", 3, 11)
    catalog = EdgesCatalog(InMemoryEdgesRepository((target, other)))

    catalog.delete_edges(target)

    assert catalog.edges_rows() == (other,)


def test_delete_edges_raises_edges_not_found_when_missing():
    catalog = EdgesCatalog(InMemoryEdgesRepository(()))
    missing = Edges("std", 2, 5)

    with pytest.raises(EdgesNotFound):
        catalog.delete_edges(missing)


def test_create_edges_appends_row():
    catalog = EdgesCatalog(InMemoryEdgesRepository(()))
    new_edges = Edges("std", 2, 5)

    catalog.create_edges(new_edges)

    assert catalog.edges_rows() == (new_edges,)


def test_create_edges_raises_edges_triple_exists_when_duplicate():
    existing = Edges("std", 2, 5)
    catalog = EdgesCatalog(InMemoryEdgesRepository((existing,)))

    with pytest.raises(EdgesTripleExists):
        catalog.create_edges(Edges("std", 2, 5))