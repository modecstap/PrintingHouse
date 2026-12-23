"""Springs."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = ["SpringRow"]

_MONEY = Numeric(18, 4)

class SpringRow(Base):  # pylint: disable=too-few-public-methods
    """Spring catalog row (bobbin or strip)."""

    __tablename__ = "springs"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('BOBBIN', 'STRIP')",
            name="ck_springs_kind",
        ),
        CheckConstraint(
            "(kind = 'BOBBIN' AND length IS NULL) OR "
            "(kind = 'STRIP' AND length IS NOT NULL AND length > 0)",
            name="ck_springs_length",
        ),
        CheckConstraint(
            "diameter > 0",
            name="ck_springs_diameter",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    kind: Mapped[str] = mapped_column(Text)
    length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diameter: Mapped[int] = mapped_column(Integer)
