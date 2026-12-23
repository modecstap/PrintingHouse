"""Cutter equipment."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["CutterRow"]

_MONEY = Numeric(18, 4)


class CutterRow(Base):  # pylint: disable=too-few-public-methods
    """Cutter Row.
    """
    __tablename__ = "cutters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    max_stack: Mapped[int] = mapped_column(Integer)
