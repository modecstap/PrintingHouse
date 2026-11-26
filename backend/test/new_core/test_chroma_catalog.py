"""ChromaCatalog application service."""

import pytest

from backend.new_core.application_services.chroma.catalog import ChromaCatalog
from backend.new_core.chroma import Chroma
from backend.new_core.chroma_repository import ChromaAlreadyExists, ChromaNotFound
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import InMemoryChromaRepository
from backend.test.new_core.test_print_run import chroma_four_zero


def test_chroma_rows_omits_rows_with_empty_name():
    named = chroma_four_zero()
    unnamed = Chroma(
        name="",
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(0),
    )
    catalog = ChromaCatalog(InMemoryChromaRepository((unnamed, named)))

    rows = catalog.chroma_rows()

    assert rows == (named,)


def test_delete_chroma_removes_matching_row():
    target = chroma_four_zero()
    other = Chroma(
        name="4+4",
        cyan=Percent(200),
        magenta=Percent(200),
        yellow=Percent(200),
        black=Percent(200),
    )
    catalog = ChromaCatalog(InMemoryChromaRepository((target, other)))

    catalog.delete_chroma(target)

    assert catalog.chroma_rows() == (other,)


def test_delete_chroma_raises_chroma_not_found_when_missing():
    catalog = ChromaCatalog(InMemoryChromaRepository(()))
    missing = chroma_four_zero()

    with pytest.raises(ChromaNotFound):
        catalog.delete_chroma(missing)


def test_create_chroma_appends_row():
    catalog = ChromaCatalog(InMemoryChromaRepository(()))
    new_chroma = chroma_four_zero()

    catalog.create_chroma(new_chroma)

    assert catalog.chroma_rows() == (new_chroma,)


def test_create_chroma_raises_chroma_already_exists_when_duplicate():
    existing = chroma_four_zero()
    catalog = ChromaCatalog(InMemoryChromaRepository((existing,)))

    with pytest.raises(ChromaAlreadyExists):
        catalog.create_chroma(chroma_four_zero())