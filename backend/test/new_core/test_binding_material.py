"""Binding material formulas for staple, glue, hardcover, and spiral."""

from decimal import Decimal

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.spring import BobbinSpring, SpringID
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.equipment.glue_binder import GlueBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.glue_operator import GlueOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.product import (
    BindingSide,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.pricing.binding import material
from backend.new_core.values.money import Money


__all__ = [
    "test_staple_material_is_price_times_count",
    "test_glue_material_is_price_times_meters",
    "test_hardcover_material_is_zero",
    "test_material_requires_spring_for_spiral",
    "test_spiral_material_is_length_price_times_count",
    "test_staple_binding_rejects_zero_count",
]


def test_staple_material_is_price_times_count() -> None:
    """Staple material is catalog price times staple count."""
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(0),
        operator_id=StapleOperatorID(0),
        binder_id=StapleBinderID(0),
        staple_count=3,
    )
    staple = Staple(StapleID(0), "скоба", Money(Decimal("10")))
    assert material(binding, 1, staple=staple) == Money(Decimal("30"))


def test_glue_material_is_price_times_meters() -> None:
    """Glue material is price per meter times binding length in meters."""
    binding = GlueBinding(
        side=BindingSide.LONG,
        glue_id=GlueID(0),
        operator_id=GlueOperatorID(0),
        binder_id=GlueBinderID(0),
    )
    glue = Glue(GlueID(0), "клей", Money(Decimal(100)))
    assert material(binding, 297, glue=glue) == Money(Decimal("29.70"))


def test_hardcover_material_is_zero() -> None:
    """Hardcover binding material is always zero."""
    binding = HardcoverBinding(side=BindingSide.LONG, salary=Money.zero())
    assert material(binding, 999) == Money.zero()


def test_material_requires_spring_for_spiral() -> None:
    """Spiral binding without a spring is a call error, not zero money."""
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=SpringID(1),
        operator_id=SpiralOperatorID(0),
        binder_id=SpiralBinderID(0),
        spring_count=1,
    )
    with pytest.raises(TypeError):
        material(binding, 210)


def test_spiral_material_is_length_price_times_count() -> None:
    """Spiral material is bobbin length cost times spring count."""
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=SpringID(0),
        operator_id=SpiralOperatorID(0),
        binder_id=SpiralBinderID(0),
        spring_count=3,
    )
    bobbin = BobbinSpring(
        SpringID(0),
        "бабина",
        Money(Decimal(100)),
        diameter=9,
    )
    assert material(binding, 210, spring=bobbin) == Money(Decimal("63.00"))


def test_staple_binding_rejects_zero_count() -> None:
    """Staple count below 1 is rejected on construction."""
    with pytest.raises(InvalidInput):
        StapleBinding(
            side=BindingSide.LONG,
            staple_id=StapleID(0),
            operator_id=StapleOperatorID(0),
            binder_id=StapleBinderID(0),
            staple_count=0,
        )


def test_spiral_binding_rejects_zero_count() -> None:
    """Spring count below 1 is rejected on construction."""
    with pytest.raises(InvalidInput):
        SpiralBinding(
            side=BindingSide.LONG,
            spring_id=SpringID(0),
            operator_id=SpiralOperatorID(0),
            binder_id=SpiralBinderID(0),
            spring_count=0,
        )