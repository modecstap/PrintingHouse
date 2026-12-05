"""CoatingCatalog application service."""

import pytest

from backend.new_core.coating import (
    Coating,
    CoatingAlreadyExists,
    CoatingCatalog,
    CoatingNotFound,
)
from backend.test.new_core.in_memory_repositories import InMemoryCoatingRepository


def test_coatings_lists_every_stored_row():
    matte = Coating("Матовая")
    glossy = Coating("Глянцевая")
    catalog = CoatingCatalog(InMemoryCoatingRepository((matte, glossy)))

    assert catalog.coatings() == (matte, glossy)


def test_delete_coating_removes_matching_row():
    target = Coating("Матовая")
    other = Coating("Глянцевая")
    catalog = CoatingCatalog(InMemoryCoatingRepository((target, other)))

    catalog.delete_coating(target)

    assert catalog.coatings() == (other,)


def test_delete_coating_raises_coating_not_found_when_missing():
    catalog = CoatingCatalog(InMemoryCoatingRepository(()))
    missing = Coating("Матовая")

    with pytest.raises(CoatingNotFound):
        catalog.delete_coating(missing)


def test_create_coating_appends_row():
    catalog = CoatingCatalog(InMemoryCoatingRepository(()))
    new_coating = Coating("Матовая")

    catalog.create_coating(new_coating)

    assert catalog.coatings() == (new_coating,)


def test_create_coating_raises_coating_already_exists_when_duplicate():
    existing = Coating("Матовая")
    catalog = CoatingCatalog(InMemoryCoatingRepository((existing,)))

    with pytest.raises(CoatingAlreadyExists):
        catalog.create_coating(Coating("Матовая"))