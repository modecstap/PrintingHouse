"""Binding material money from the binding kind and an optional spring."""

from backend.new_core.materials.spring import Spring
from backend.new_core.order.binding import (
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
    spring: Spring | None = None,
) -> Money:
    """Returns material money for one product of this binding.

    Staple, glue, and hardcover use ``material_price``. Spiral uses the
    catalog spring for the binding length.

    :param binding: the product binding.
    :param binding_length_mm: product binding edge length in millimeters.
    :param spring: catalog spring; required for spiral, ignored otherwise.

    :raises TypeError: if ``binding`` is spiral and ``spring`` is missing,
        or if ``binding`` is not a known binding subclass.
    :raises InvalidInput: if a strip spring is shorter than the binding.

    :return: non-negative material cost for one product.
    """
    if isinstance(binding, (StapleBinding, GlueBinding, HardcoverBinding)):
        return binding.material_price
    if isinstance(binding, SpiralBinding):
        if spring is None:
            raise TypeError("material: SpiralBinding requires a Spring")
        return spring.material_for_length(binding_length_mm)
    raise TypeError(
        f"material: unsupported binding type {type(binding).__name__}"
    )
