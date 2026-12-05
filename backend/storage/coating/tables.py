"""Coating catalog rows."""

from sqlalchemy import Identity, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "CoatingRow",
]


class CoatingRow(Base):  # pylint: disable=too-few-public-methods
    """Coating catalog row."""

    __tablename__ = "coatings"
    __table_args__ = (
        UniqueConstraint("name", name="uq_coatings_name"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(Text)