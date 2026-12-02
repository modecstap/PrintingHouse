"""Parts and polymorphic operation subtype rows."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Identity,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base


__all__ = [
    "PartRow",
    "PartOperationRow",
    "PartPrintRow",
    "PartLaminateRow",
    "PartCutRow",
    "PartDieCutRow",
]


class PartRow(Base):  # pylint: disable=too-few-public-methods
    """Part Row.
    """
    __tablename__ = "parts"
    __table_args__ = (
        CheckConstraint(
            "lamination IN ('DONT', 'ONE_ZERO', 'ONE_ONE')",
            name="ck_parts_lamination",
        ),
        CheckConstraint(
            "(lamination = 'DONT' AND film_id IS NULL) OR "
            "(lamination IN ('ONE_ZERO', 'ONE_ONE') AND film_id IS NOT NULL)",
            name="ck_parts_film_for_lamination",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    format_id: Mapped[int] = mapped_column(ForeignKey("formats.id"))
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheets.id"))
    edges_id: Mapped[int] = mapped_column(ForeignKey("edges.id"))
    paper_type: Mapped[str] = mapped_column(Text)
    paper_density: Mapped[int] = mapped_column(Integer)
    chroma_id: Mapped[int] = mapped_column(ForeignKey("chroma.id"))
    lamination: Mapped[str] = mapped_column(Text)
    film_id: Mapped[int | None] = mapped_column(
        ForeignKey("films.id"),
        nullable=True,
    )
    die_cut: Mapped[bool] = mapped_column(Boolean)


class PartOperationRow(Base):  # pylint: disable=too-few-public-methods
    """Part Operation Row.
    """
    __tablename__ = "part_operations"
    __table_args__ = (
        UniqueConstraint("part_id", "position"),
        UniqueConstraint(
            "part_id",
            "kind",
            name="uq_part_operations_part_id_kind",
        ),
        CheckConstraint("times >= 1", name="ck_part_operations_times"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    part_id: Mapped[int] = mapped_column(
        ForeignKey("parts.id", ondelete="CASCADE"),
    )
    position: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(16))
    times: Mapped[int] = mapped_column(Integer)


class PartPrintRow(Base):  # pylint: disable=too-few-public-methods
    """Part Print Row.
    """
    __tablename__ = "part_prints"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("part_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    printer_id: Mapped[int] = mapped_column(ForeignKey("printers.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("press_operators.id"))


class PartLaminateRow(Base):  # pylint: disable=too-few-public-methods
    """Part Laminate Row.
    """
    __tablename__ = "part_laminates"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("part_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    laminator_id: Mapped[int] = mapped_column(ForeignKey("laminators.id"))
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("laminator_operators.id"))


class PartCutRow(Base):  # pylint: disable=too-few-public-methods
    """Part Cut Row.
    """
    __tablename__ = "part_cuts"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("part_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    cutter_id: Mapped[int] = mapped_column(ForeignKey("cutters.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("cutter_operators.id"))


class PartDieCutRow(Base):  # pylint: disable=too-few-public-methods
    """Part Die Cut Row.
    """
    __tablename__ = "part_die_cuts"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("part_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("die_cutter_operators.id"))
