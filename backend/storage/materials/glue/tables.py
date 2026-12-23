"""Glues."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["GlueRow"]

_MONEY = Numeric(18, 4)

class GlueRow(Base):  # pylint: disable=too-few-public-methods
    """Glue Row."""

    __tablename__ = "glues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
