"""Binding material money from the binding kind and catalog rows."""

from decimal import Decimal

from backend.new_core.materials.glue import Glue
from backend.new_core.materials.spring import Spring
from backend.new_core.materials.staple import Staple
from backend.new_core.product import (
    Binding,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.values.money import Money


__all__ = ["material"]


def material(
    binding: Binding,
    binding_length_mm: int,
    *,
    staple: Staple | None = None,
    glue: Glue | None = None,
    spring: Spring | None = None,
) -> Money:
    """Returns material money for one product of this binding.

    :param binding: the product binding.
    :param binding_length_mm: product binding edge length in millimeters.
    :param staple: catalog staple; required for staple binding.
    :param glue: catalog glue; required for glue binding.
    :param spring: catalog spring; required for spiral binding.

    :raises TypeError: if a required catalog row is missing or binding is unknown.
    :raises InvalidInput: if a strip spring is shorter than the binding.

    :return: non-negative material cost for one product.
    """
    if isinstance(binding, StapleBinding):
        if staple is None:
            raise TypeError("material: StapleBinding requires a Staple")
        return staple.price * binding.staple_count
    if isinstance(binding, GlueBinding):
        if glue is None:
            raise TypeError("material: GlueBinding requires a Glue")
        meters = Decimal(binding_length_mm) / Decimal(1000)
        return glue.price * meters
    if isinstance(binding, SpiralBinding):
        if spring is None:
            raise TypeError("material: SpiralBinding requires a Spring")
        return spring.material_for_length(binding_length_mm) * binding.spring_count
    if isinstance(binding, HardcoverBinding):
        return Money.zero()
    raise TypeError(
        f"material: unsupported binding type {type(binding).__name__}"
    )