"""Spring catalog replace and create use cases."""

from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringCatalog,
    SpringFactory,
    SpringKind,
)
from backend.new_core.values import Money
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository


def _catalog() -> SpringCatalog:
    springs = InMemorySpringRepository()
    return SpringCatalog(springs, SpringFactory(springs))


def test_replace_bobbin_spring_rejects_kind_change() -> None:
    """Replace cannot change bobbin to strip; stored row stays bobbin."""
    catalog = _catalog()
    spring_id = catalog.create_spring(
        "бабина",
        Money(Decimal("1")),
        SpringKind.BOBBIN,
        None,
        9,
    )

    with pytest.raises(InvalidInput, match="нельзя сменить тип"):
        catalog.replace_spring(
            spring_id,
            "бабина",
            Money(Decimal("1")),
            SpringKind.STRIP,
            500,
            9,
        )

    assert isinstance(catalog.spring(spring_id), BobbinSpring)