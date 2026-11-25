"""Orders, blocks, and product additional work."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "OrderRow",
    "OrderBlockRow",
    "OrderAdditionalWorkRow",
]

_MONEY = Numeric(18, 4)


class OrderRow(Base):  # pylint: disable=too-few-public-methods
    """Order Row.
    """
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "(binding_type IS NULL AND binding_side IS NULL "
            "AND binding_material_price IS NULL AND binding_salary IS NULL "
            "AND binding_spring_id IS NULL) OR "
            "(binding_type IN ('STAPLE', 'GLUE', 'HARDCOVER') "
            "AND binding_side IN ('SHORT', 'LONG') "
            "AND binding_salary IS NOT NULL "
            "AND binding_material_price IS NOT NULL "
            "AND binding_spring_id IS NULL) OR "
            "(binding_type = 'SPIRAL' "
            "AND binding_side IN ('SHORT', 'LONG') "
            "AND binding_salary IS NOT NULL "
            "AND binding_spring_id IS NOT NULL "
            "AND binding_material_price IS NULL)",
            name="ck_orders_binding",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    parts_markup: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0")
    description: Mapped[str] = mapped_column(
        Text, nullable=False, server_default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    binding_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    binding_side: Mapped[str | None] = mapped_column(Text, nullable=True)
    binding_material_price: Mapped[Decimal | None] = mapped_column(
        _MONEY, nullable=True,
    )
    binding_salary: Mapped[Decimal | None] = mapped_column(_MONEY, nullable=True)
    binding_spring_id: Mapped[int | None] = mapped_column(
        ForeignKey("springs.id"),
        nullable=True,
    )


class OrderBlockRow(Base):  # pylint: disable=too-few-public-methods
    """Order Block Row.
    """
    __tablename__ = "order_blocks"

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"), unique=True)


class OrderAdditionalWorkRow(Base):  # pylint: disable=too-few-public-methods
    """Order Additional Work Row.
    """
    __tablename__ = "order_additional_works"

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(_MONEY)
    description: Mapped[str] = mapped_column(Text)
    markup: Mapped[int] = mapped_column(Integer)
