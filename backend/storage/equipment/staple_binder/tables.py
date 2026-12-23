"""Staple Binder equipment."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["StapleBinderRow"]

_MONEY = Numeric(18, 4)


class StapleBinderRow(Base):  # pylint: disable=too-few-public-methods
    """Staple binder Row."""

    __tablename__ = "staple_binders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
