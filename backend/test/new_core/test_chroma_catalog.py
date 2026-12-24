"""ChromaCatalog application service."""

import pytest

from backend.new_core.chroma import (
    Chroma,
    ChromaAlreadyExists,
    ChromaCatalog,
    ChromaNotFound,
)
from backend.new_core.errors import InvalidInput
from backend.new_core.values.percent import Percent
from backend.test.new_core.in_memory_repositories import InMemoryChromaRepository
from backend.test.new_core.test_print_run import chroma_four_zero


def test_chroma_rejects_empty_name():
    with pytest.raises(InvalidInput, match=r"^Chroma: название не задано$"):
        Chroma(
            name="",
            cyan=Percent(0),
            magenta=Percent(0),
            yellow=Percent(0),
            black=Percent(0),
        )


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