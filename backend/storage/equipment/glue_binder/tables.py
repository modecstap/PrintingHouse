"""Glue Binder equipment."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["GlueBinderRow"]

_MONEY = Numeric(18, 4)


class GlueBinderRow(Base):  # pylint: disable=too-few-public-methods
    """Glue binder Row."""

    __tablename__ = "glue_binders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
