"""Binding material formulas for staple, glue, hardcover, and spiral."""

from decimal import Decimal
import re

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring import BobbinSpring, SpringID, StripSpring
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.order.binding_material import material
from backend.new_core.values.money import Money


__all__ = [
    "test_material_returns_fixed_price_for_non_spiral",
    "test_material_uses_bobbin_spring_for_spiral",
    "test_material_rejects_strip_shorter_than_binding",
    "test_material_requires_spring_for_spiral",
]


def _price() -> Money:
    return Money(Decimal("10"))


@pytest.mark.parametrize(
    "binding",
    [
        StapleBinding(
            side=BindingSide.LONG, material_price=_price(), salary=Money.zero()
        ),
        GlueBinding(
            side=BindingSide.LONG, material_price=_price(), salary=Money.zero()
        ),
        HardcoverBinding(
            side=BindingSide.LONG, material_price=_price(), salary=Money.zero()
        ),
    ],
)
def test_material_returns_fixed_price_for_non_spiral(binding: Binding) -> None:
    """Staple, glue, and hardcover ignore length and a passed spring."""
    spring = BobbinSpring(SpringID(1), "бабина", Money(Decimal(100)))
    assert material(binding, 1, spring) == _price()
    assert material(binding, 999) == _price()


def test_material_uses_bobbin_spring_for_spiral() -> None:
    """Bobbin 100 per meter and 210 mm binding yields 21."""
    binding = SpiralBinding(
        side=BindingSide.LONG, spring_id=SpringID(1), salary=Money.zero()
    )
    spring = BobbinSpring(SpringID(1), "бабина", Money(Decimal(100)))
    assert material(binding, 210, spring) == Money(Decimal("21"))


def test_material_rejects_strip_shorter_than_binding() -> None:
    """100 mm strip cannot cover 148 mm binding."""
    binding = SpiralBinding(
        side=BindingSide.LONG, spring_id=SpringID(1), salary=Money.zero()
    )
    spring = StripSpring(
        SpringID(1), "полоска", Money(Decimal(40)), length=100
    )
    message = (
        "StripSpring: полоска короче переплёта, "
        "длина полоски=100 мм, длина переплёта=148 мм"
    )
    with pytest.raises(InvalidInput, match=f"^{re.escape(message)}$"):
        material(binding, 148, spring)


def test_material_requires_spring_for_spiral() -> None:
    """Spiral binding without a spring is a call error, not zero money."""
    binding = SpiralBinding(
        side=BindingSide.LONG, spring_id=SpringID(1), salary=Money.zero()
    )
    with pytest.raises(TypeError):
        material(binding, 210)
