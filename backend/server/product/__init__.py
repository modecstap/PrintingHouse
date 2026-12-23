"""Product HTTP DTOs and mapping."""

from backend.server.product.dto import (
    AdditionalWorkDto,
    BindingDto,
    PageDto,
    PageSpecificationDto,
    ProductDto,
)
from backend.server.product.mapping import (
    additional_work_from_dto,
    additional_work_to_dto,
    binding_to_dto,
    page_specification_from_dto,
    page_specification_to_dto,
    product_from_dto,
    product_to_dto,
)

__all__ = [
    "AdditionalWorkDto",
    "BindingDto",
    "PageDto",
    "PageSpecificationDto",
    "ProductDto",
    "product_from_dto",
    "product_to_dto",
    "page_specification_from_dto",
    "page_specification_to_dto",
    "binding_to_dto",
    "additional_work_to_dto",
    "additional_work_from_dto",
]