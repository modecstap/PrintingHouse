"""In-memory spring catalog repository."""

from decimal import Decimal

import pytest

from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring_repository import SpringNotFound
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository


__all__ = [
    "test_spring_repository_add_take_all_replace_delete",
    "test_spring_repository_missing_raises",
]


def test_spring_repository_add_take_all_replace_delete() -> None:
    """``add``, ``take_all``, ``replace``, and ``delete`` round-trip springs."""
    repo = InMemorySpringRepository()
    price = Money(Decimal("100"))
    bobbin_id = repo.add("бабина", price, SpringKind.BOBBIN, length=None)
    strip_id = repo.add(
        "полоска",
        Money(Decimal("40")),
        SpringKind.STRIP,
        length=500,
    )
    assert bobbin_id != strip_id
    loaded = repo.take_all()
    assert len(loaded) == 2
    assert isinstance(loaded[0], BobbinSpring)
    assert isinstance(loaded[1], StripSpring)

    updated = BobbinSpring(
        bobbin_id,
        "новая бабина",
        Money(Decimal("120")),
    )
    repo.replace(updated)
    assert repo.take(bobbin_id) == updated

    repo.delete(strip_id)
    assert repo.take_all() == (updated,)


@pytest.mark.parametrize(
    ("method", "args"),
    [
        ("take", (SpringID(404),)),
        ("delete", (SpringID(404),)),
    ],
)
def test_spring_repository_missing_raises(
    method: str,
    args: tuple[SpringID, ...],
) -> None:
    """Unknown ids raise ``SpringNotFound``."""
    repo = InMemorySpringRepository()
    with pytest.raises(SpringNotFound):
        getattr(repo, method)(*args)