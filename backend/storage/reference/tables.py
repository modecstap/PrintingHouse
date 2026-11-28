"""Named references to exemplar orders."""

from sqlalchemy import ForeignKey, Identity, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base


__all__ = ["OrderReferenceRow"]

class OrderReferenceRow(Base):  # pylint: disable=too-few-public-methods
    """Order Reference Row.
    """
    __tablename__ = "order_references"
    __table_args__ = (
        UniqueConstraint(
            "name",
            "description",
            "order_id",
            name="uq_order_references_name_description_order_id",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
