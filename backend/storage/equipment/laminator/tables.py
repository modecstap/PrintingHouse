"""Laminator equipment."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["LaminatorRow"]

_MONEY = Numeric(18, 4)


class LaminatorRow(Base):  # pylint: disable=too-few-public-methods
    """Laminator Row.
    """
    __tablename__ = "laminators"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('ROLL', 'PACKET')",
            name="ck_laminators_kind",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    startup: Mapped[Decimal] = mapped_column(_MONEY)
    kind: Mapped[str] = mapped_column(Text)
