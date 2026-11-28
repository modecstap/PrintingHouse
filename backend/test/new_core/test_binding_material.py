"""Binding material formulas for staple, glue, hardcover, and spiral."""

from decimal import Decimal

import pytest

from backend.new_core.materials.spring import BobbinSpring, SpringID
from backend.new_core.order.binding import (
    Binding,
    BindingSide,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.accountant.binding_material import material
from backend.new_core.values.money import Money


__all__ = [
    "test_material_returns_fixed_price_for_non_spiral",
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


def test_material_requires_spring_for_spiral() -> None:
    """Spiral binding without a spring is a call error, not zero money."""
    binding = SpiralBinding(
        side=BindingSide.LONG, spring_id=SpringID(1), salary=Money.zero()
    )
    with pytest.raises(TypeError):
        material(binding, 210)
