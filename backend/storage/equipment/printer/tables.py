"""Printer equipment."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["PrinterRow"]

_MONEY = Numeric(18, 4)


class PrinterRow(Base):  # pylint: disable=too-few-public-methods
    """Printer Row.
    """
    __tablename__ = "printers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
    cyan: Mapped[Decimal] = mapped_column(_MONEY)
    magenta: Mapped[Decimal] = mapped_column(_MONEY)
    yellow: Mapped[Decimal] = mapped_column(_MONEY)
    black: Mapped[Decimal] = mapped_column(_MONEY)
