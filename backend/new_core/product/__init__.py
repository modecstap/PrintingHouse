"""Page finish and product composition."""

from backend.new_core.product.additional_work import AdditionalWork
from backend.new_core.product.binding import (
    Binding,
    BindingSide,
    BindingType,
    GlueBinding,
    HardcoverBinding,
    SpiralBinding,
    StapleBinding,
)
from backend.new_core.product.lamination import Lamination
from backend.new_core.product.page_specification import PageSpecification
from backend.new_core.product.product import Product


__all__ = [
    "AdditionalWork",
    "Binding",
    "BindingSide",
    "BindingType",
    "GlueBinding",
    "HardcoverBinding",
    "Lamination",
    "PageSpecification",
    "Product",
    "SpiralBinding",
    "StapleBinding",
]