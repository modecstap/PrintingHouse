"""Builds a binding estimate from a product and the spring catalog."""

from backend.new_core.materials.spring_repository import SpringRepository
from backend.new_core.order.binding import SpiralBinding
from backend.new_core.accountant.binding_estimate import BindingEstimate
from backend.new_core.accountant.binding_material import material
from backend.new_core.order.product import Product


__all__ = ["BindingEstimateFactory"]


class BindingEstimateFactory:
    """Resolves the spring catalog and assembles a product binding estimate."""

    def __init__(self, springs: SpringRepository) -> None:
        """Initializes this instance.

        :param springs: spring catalog for spiral binding material.
        """
        self._springs = springs

    def for_product(self, product: Product) -> BindingEstimate:
        """Returns the binding estimate for this product.

        Missing binding yields a zero estimate and does not read the catalog.

        :param product: the product.

        :raises CatalogNotFound: if spiral ``spring_id`` is missing.
        :raises InvalidInput: if a strip spring is shorter than the binding.

        :return: the BindingEstimate result. Never ``None``.
        """
        binding = product.binding
        if binding is None:
            return BindingEstimate.zero()
        length = product.binding_length_mm()
        if isinstance(binding, SpiralBinding):
            spring = self._springs.take(binding.spring_id)
            priced = material(binding, length, spring)
        else:
            priced = material(binding, length)
        return BindingEstimate.create(material=priced, work=binding.salary)
