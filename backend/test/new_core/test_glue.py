"""Glue entity lifecycle: factory new/rehydrate, replace, equality."""

from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.glue import Glue, GlueFactory, GlueID
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import InMemoryGlueRepository


def test_glue_new_rejects_blank_name() -> None:
    """new rejects empty name with the same message as stripped_required_name."""
    factory = GlueFactory(InMemoryGlueRepository())
    price = Money(Decimal("1"))
    with pytest.raises(InvalidInput, match="название не задано"):
        factory.new("   ", price)


def test_glue_replace_updates_fields_keeps_id() -> None:
    """replace changes name and price while id stays the same."""
    glue = Glue(GlueID(3), "a", Money(Decimal("1")))
    glue.replace("b", Money(Decimal("2")))
    assert glue.id == GlueID(3)
    assert glue.name == "b"
    assert glue.price == Money(Decimal("2"))


def test_glue_equality_is_by_id_only() -> None:
    """Two glues with the same id are equal even when other fields differ."""
    first = Glue(GlueID(1), "a", Money(Decimal("1")))
    second = Glue(GlueID(1), "b", Money(Decimal("2")))
    different = Glue(GlueID(2), "a", Money(Decimal("1")))
    assert first == second
    assert first != different


def test_glue_rehydrate_blank_name_is_corrupt() -> None:
    """rehydrate keeps whitespace name and marks the row corrupt."""
    glue = GlueFactory.rehydrate(GlueID(0), "   ", Money(Decimal("1")))
    assert glue.name == "   "
    assert glue.is_corrupt


def test_glue_rehydrate_does_not_allocate_id() -> None:
    """rehydrate never calls repository next_id."""
    next_id_calls = 0

    class SpyRepo(InMemoryGlueRepository):
        def next_id(self) -> GlueID:
            nonlocal next_id_calls
            next_id_calls += 1
            return super().next_id()

    factory = GlueFactory(SpyRepo())
    glue = factory.rehydrate(GlueID(5), "клей", Money(Decimal("1")))
    assert glue.id == GlueID(5)
    assert next_id_calls == 0