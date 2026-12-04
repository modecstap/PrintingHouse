"""Spring catalog value objects and material formulas."""

import re
from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringID,
    StripSpring,
)
from backend.new_core.values.money import Money


__all__ = [
    "test_spring_id_rejects_negative",
    "test_bobbin_spring_rejects_blank_name",
    "test_strip_spring_rejects_blank_name",
    "test_spring_name_strips_surrounding_whitespace",
    "test_strip_spring_rejects_non_positive_length",
    "test_bobbin_spring_rejects_non_positive_diameter",
    "test_strip_spring_rejects_non_positive_diameter",
    "test_bobbin_material_for_length_per_meter",
    "test_strip_spring_material_two_pieces_from_ac",
    "test_strip_spring_rejects_shorter_than_binding",
]


def _spring_id() -> SpringID:
    return SpringID(1)


def test_spring_id_rejects_negative() -> None:
    """Negative catalog ids are rejected."""
    with pytest.raises(InvalidInput, match=r"^spring id: id меньше 0"):
        SpringID(-1)


@pytest.mark.parametrize("raw", ["", "   "])
def test_bobbin_spring_rejects_blank_name(raw: str) -> None:
    """Empty or whitespace-only bobbin names are rejected."""
    with pytest.raises(InvalidInput, match=r"^BobbinSpring: имя не задано$"):
        BobbinSpring(_spring_id(), raw, Money(Decimal(1)), diameter=9)


@pytest.mark.parametrize("raw", ["", "  \t  "])
def test_strip_spring_rejects_blank_name(raw: str) -> None:
    """Empty or whitespace-only strip names are rejected."""
    with pytest.raises(InvalidInput, match=r"^StripSpring: имя не задано$"):
        StripSpring(
            _spring_id(),
            raw,
            Money(Decimal(1)),
            length=100,
            diameter=9,
        )


def test_spring_name_strips_surrounding_whitespace() -> None:
    """Surrounding spaces are removed from the canonical name."""
    bobbin = BobbinSpring(
        _spring_id(),
        "  бабина  ",
        Money(Decimal(10)),
        diameter=9,
    )
    strip = StripSpring(
        _spring_id(),
        "  полоска ",
        Money(Decimal(10)),
        length=500,
        diameter=9,
    )
    assert bobbin.name == "бабина"
    assert strip.name == "полоска"


@pytest.mark.parametrize("length", [0, -1])
def test_strip_spring_rejects_non_positive_length(length: int) -> None:
    """Strip length must be a positive integer."""
    with pytest.raises(
        InvalidInput,
        match=rf"^StripSpring: длина должна быть положительной, длина={length} мм$",
    ):
        StripSpring(
            _spring_id(),
            "полоска",
            Money(Decimal(1)),
            length=length,
            diameter=9,
        )


@pytest.mark.parametrize("diameter", [0, -1])
def test_bobbin_spring_rejects_non_positive_diameter(diameter: int) -> None:
    """Bobbin diameter must be a positive integer."""
    with pytest.raises(
        InvalidInput,
        match=(
            rf"^BobbinSpring: диаметр должен быть положительным, "
            rf"диаметр={diameter} мм$"
        ),
    ):
        BobbinSpring(
            _spring_id(),
            "бабина",
            Money(Decimal(1)),
            diameter=diameter,
        )


@pytest.mark.parametrize("diameter", [0, -1])
def test_strip_spring_rejects_non_positive_diameter(diameter: int) -> None:
    """Strip diameter must be a positive integer."""
    with pytest.raises(
        InvalidInput,
        match=(
            rf"^StripSpring: диаметр должен быть положительным, "
            rf"диаметр={diameter} мм$"
        ),
    ):
        StripSpring(
            _spring_id(),
            "полоска",
            Money(Decimal(1)),
            length=100,
            diameter=diameter,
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