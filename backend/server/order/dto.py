"""Order HTTP DTOs."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from backend.server.product.dto import ProductDto

__all__ = [
    "OrderWriteDto",
    "OrderDto",
    "OrderReportDto",
    "SaveOrderResponseDto",
]


class OrderWriteDto(BaseModel):
    """Order Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    product: ProductDto
    count: int
    description: str = ""


class OrderDto(BaseModel):
    """Order Dto.
    """
    id: int
    count: int
    description: str
    created_at: datetime
    product: ProductDto


class OrderReportDto(BaseModel):
    """Order Report Dto.
    """
    product_price: str
    order_price: str
    income: str
    impositions: tuple[int, ...]


class SaveOrderResponseDto(BaseModel):
    """Save Order Response Dto.
    """
    id: int