"""Staples."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["StapleRow"]

_MONEY = Numeric(18, 4)

class StapleRow(Base):  # pylint: disable=too-few-public-methods
    """Staple Row."""

    __tablename__ = "staples"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
