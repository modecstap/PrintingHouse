"""Spring catalog value objects and material formulas."""

import re
from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringFactory,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import InMemorySpringRepository


__all__ = [
    "test_spring_id_rejects_negative",
    "test_bobbin_spring_new_rejects_blank_name",
    "test_strip_spring_new_rejects_blank_name",
    "test_spring_new_strips_surrounding_whitespace",
    "test_strip_spring_new_rejects_non_positive_length",
    "test_bobbin_spring_new_rejects_non_positive_diameter",
    "test_strip_spring_new_rejects_non_positive_diameter",
    "test_bobbin_material_for_length_per_meter",
    "test_strip_spring_material_two_pieces_from_ac",
    "test_strip_spring_rejects_shorter_than_binding",
    "test_bobbin_spring_replace_rejects_kind_change",
    "test_spring_rehydrate_strip_without_length_is_corrupt",
]


def _spring_id() -> SpringID:
    return SpringID(1)


def _spring_factory() -> SpringFactory:
    return SpringFactory(InMemorySpringRepository())


def test_spring_id_rejects_negative() -> None:
    """Negative catalog ids are rejected."""
    with pytest.raises(InvalidInput, match=r"^spring id: id меньше 0"):
        SpringID(-1)


@pytest.mark.parametrize("raw", ["", "   "])
def test_bobbin_spring_new_rejects_blank_name(raw: str) -> None:
    """Empty or whitespace-only bobbin names are rejected on new."""
    with pytest.raises(InvalidInput, match=r"^BobbinSpring: имя не задано$"):
        _spring_factory().new(raw, Money(Decimal(1)), SpringKind.BOBBIN, None, 9)


@pytest.mark.parametrize("raw", ["", "  \t  "])
def test_strip_spring_new_rejects_blank_name(raw: str) -> None:
    """Empty or whitespace-only strip names are rejected on new."""
    with pytest.raises(InvalidInput, match=r"^StripSpring: имя не задано$"):
        _spring_factory().new(
            raw,
            Money(Decimal(1)),
            SpringKind.STRIP,
            100,
            9,
        )


def test_spring_new_strips_surrounding_whitespace() -> None:
    """Surrounding spaces are removed from the canonical name on new."""
    factory = _spring_factory()
    bobbin = factory.new(
        "  бабина  ",
        Money(Decimal(10)),
        SpringKind.BOBBIN,
        None,
        9,
    )
    strip = factory.new(
        "  полоска ",
        Money(Decimal(10)),
        SpringKind.STRIP,
        500,
        9,
    )
    assert bobbin.name == "бабина"
    assert strip.name == "полоска"


@pytest.mark.parametrize("length", [0, -1])
def test_strip_spring_new_rejects_non_positive_length(length: int) -> None:
    """Strip length must be a positive integer on new."""
    with pytest.raises(
        InvalidInput,
        match=rf"^StripSpring: длина должна быть положительной, длина={length} мм$",
    ):
        _spring_factory().new(
            "полоска",
            Money(Decimal(1)),
            SpringKind.STRIP,
            length,
            9,
        )


@pytest.mark.parametrize("diameter", [0, -1])
def test_bobbin_spring_new_rejects_non_positive_diameter(diameter: int) -> None:
    """Bobbin diameter must be a positive integer on new."""
    with pytest.raises(
        InvalidInput,
        match=(
            rf"^BobbinSpring: диаметр должен быть положительным, "
            rf"диаметр={diameter} мм$"
        ),
    ):
        _spring_factory().new(
            "бабина",
            Money(Decimal(1)),
            SpringKind.BOBBIN,
            None,
            diameter,
        )


@pytest.mark.parametrize("diameter", [0, -1])
def test_strip_spring_new_rejects_non_positive_diameter(diameter: int) -> None:
    """Strip diameter must be a positive integer on new."""
    with pytest.raises(
        InvalidInput,
        match=(
            rf"^StripSpring: диаметр должен быть положительным, "
            rf"диаметр={diameter} мм$"
        ),
    ):
        _spring_factory().new(
            "полоска",
            Money(Decimal(1)),
            SpringKind.STRIP,
            100,
            diameter,
        )


def test_bobbin_material_for_length_per_meter() -> None:
    """100 per meter and 210 mm binding yields 21 before tax."""
    bobbin = BobbinSpring(
        _spring_id(),
        "бабина",
        Money(Decimal(100)),
        diameter=9,
    )
    assert bobbin.material_for_length(210) == Money(Decimal("21"))


def test_strip_spring_material_two_pieces_from_ac() -> None:
    """Strip 500 mm at 40 for two 210 mm bindings costs 20 per product."""
    strip = StripSpring(
        _spring_id(),
        "полоска",
        Money(Decimal(40)),
        length=500,
        diameter=9,
    )
    assert strip.material_for_length(210) == Money(Decimal(20))


def test_strip_spring_rejects_shorter_than_binding() -> None:
    """100 mm strip cannot cover 148 mm binding."""
    strip = StripSpring(
        _spring_id(),
        "полоска",
        Money(Decimal(40)),
        length=100,
        diameter=9,
    )
    message = (
        "StripSpring: полоска короче переплёта, "
        "длина полоски=100 мм, длина переплёта=148 мм"
    )
    with pytest.raises(InvalidInput, match=f"^{re.escape(message)}$"):
        strip.material_for_length(148)


def test_bobbin_spring_replace_rejects_kind_change() -> None:
    """Bobbin replace rejects switching to strip kind."""
    bobbin = BobbinSpring(
        _spring_id(),
        "бабина",
        Money(Decimal(1)),
        diameter=9,
    )
    with pytest.raises(InvalidInput, match="нельзя сменить тип"):
        bobbin.replace(
            "бабина",
            Money(Decimal("1")),
            SpringKind.STRIP,
            500,
            9,
        )


def test_spring_rehydrate_strip_without_length_is_corrupt() -> None:
    """Strip row without length loads as corrupt, not an exception."""
    spring = SpringFactory.rehydrate(
        _spring_id(),
        "полоска",
        Money(Decimal("1")),
        SpringKind.STRIP,
        None,
        9,
    )
    assert isinstance(spring, StripSpring)
    assert spring.is_corrupt