"""Paper HTTP types for the materials catalog."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, field_validator

__all__ = ["PaperDto"]


class PaperDto(BaseModel):
    """Paper Dto.
    """
    model_config = ConfigDict(extra="ignore")

    density: int
    thickness: Decimal
    name: str
    price_per_kilo: str

    @field_validator("thickness")
    @classmethod
    def validate_thickness(cls, value: Decimal) -> Decimal:
        """Validates thickness.

        :param value: the value.

        :raises ValueError: when the operation fails.

        :return: the Decimal result.
        """
        if value <= 0:
            msg = f"толщина бумаги меньше или равна 0, толщина={value} мм"
            raise ValueError(msg)
        if value != value.quantize(Decimal("0.01")):
            msg = (
                f"толщина бумаги имеет более 2 знаков после запятой, "
                f"толщина={value} мм"
            )
            raise ValueError(msg)
        return value