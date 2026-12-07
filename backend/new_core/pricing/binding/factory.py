"""Builds a binding estimate from a product and binding catalogs."""

from backend.new_core.equipment.glue_binder import GlueBinderRepository
from backend.new_core.equipment.spiral_binder import SpiralBinderRepository
from backend.new_core.equipment.staple_binder import StapleBinderRepository
from backend.new_core.materials.glue import GlueRepository
from backend.new_core.materials.spring import SpringRepository
from backend.new_core.materials.staple import StapleRepository
from backend.new_core.order.order import require_order_count
from backend.new_core.personal.glue_operator import GlueOperatorRepository
from backend.new_core.personal.spiral_operator import SpiralOperatorRepository
from backend.new_core.personal.staple_operator import StapleOperatorRepository
from backend.new_core.pricing.binding.estimate import BindingEstimate
from backend.new_core.pricing.binding.material import material
from backend.new_core.product import (
    GlueBinding,
    HardcoverBinding,
    Product,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.values.money import Money


__all__ = ["BindingEstimateFactory"]


class BindingEstimateFactory:  # pylint: disable=too-many-instance-attributes
    """Resolves binding catalogs and assembles a product binding estimate."""

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        staples: StapleRepository,
        staple_operators: StapleOperatorRepository,
        staple_binders: StapleBinderRepository,
        glues: GlueRepository,
        glue_operators: GlueOperatorRepository,
        glue_binders: GlueBinderRepository,
        springs: SpringRepository,
        spiral_operators: SpiralOperatorRepository,
        spiral_binders: SpiralBinderRepository,
    ) -> None:
        """Initializes this instance.

        :param staples: staple material catalog.
        :param staple_operators: staple operator catalog.
        :param staple_binders: staple binder machine catalog.
        :param glues: glue material catalog.
        :param glue_operators: glue operator catalog.
        :param glue_binders: glue binder machine catalog.
        :param springs: spring catalog for spiral material.
        :param spiral_operators: spiral operator catalog.
        :param spiral_binders: spiral binder machine catalog.
        """
        self._staples = staples
        self._staple_operators = staple_operators
        self._staple_binders = staple_binders
        self._glues = glues
        self._glue_operators = glue_operators
        self._glue_binders = glue_binders
        self._springs = springs
        self._spiral_operators = spiral_operators
        self._spiral_binders = spiral_binders

    def for_product(self, product: Product, count: int) -> BindingEstimate:
        """Returns the binding estimate for this product and order count.

        Missing binding yields a zero estimate and does not read catalogs.

        :param product: the product.
        :param count: order piece count; divides machine startup.

        :raises CatalogNotFound: if a catalog id is missing.
        :raises InvalidInput: if count is below 1 or a strip spring is too short.

        :return: the BindingEstimate result. Never ``None``.
        """
        require_order_count(count)
        binding = product.binding
        if binding is None:
            return BindingEstimate.zero()
        length = product.binding_length_mm()
        if isinstance(binding, StapleBinding):
            staple = self._staples.take(binding.staple_id)
            operator = self._staple_operators.take(binding.operator_id)
            binder = self._staple_binders.take(binding.binder_id)
            priced = material(binding, length, staple=staple)
            work = operator.salary_by_operation
            startup = binder.startup / count
        elif isinstance(binding, GlueBinding):
            glue = self._glues.take(binding.glue_id)
            operator = self._glue_operators.take(binding.operator_id)
            binder = self._glue_binders.take(binding.binder_id)
            priced = material(binding, length, glue=glue)
            work = operator.salary_by_operation
            startup = binder.startup / count
        elif isinstance(binding, SpiralBinding):
            spring = self._springs.take(binding.spring_id)
            operator = self._spiral_operators.take(binding.operator_id)
            binder = self._spiral_binders.take(binding.binder_id)
            priced = material(binding, length, spring=spring)
            work = operator.salary_by_operation * binding.spring_count
            startup = binder.startup / count
        elif isinstance(binding, HardcoverBinding):
            priced = material(binding, length)
            work = binding.salary
            startup = Money.zero()
        else:
            raise TypeError(
                f"for_product: unsupported binding {type(binding).__name__}"
            )
        return BindingEstimate.create(
            material=priced,
            work=work,
            startup=startup,
        )