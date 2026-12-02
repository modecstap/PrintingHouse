"""Print runs and run-scoped operations."""

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.storage.base import Base

__all__ = [
    "PrintRunRow",
    "PrintRunOperationRow",
    "PrintRunPrintRow",
    "PrintRunLaminateRow",
    "PrintRunCutRow",
    "PrintRunDieCutRow",
]


class PrintRunRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Row.
    """
    __tablename__ = "print_runs"
    __table_args__ = (
        UniqueConstraint("order_id", "position"),
        CheckConstraint(
            "lamination IS NULL OR lamination IN ('DONT', 'ONE_ZERO', 'ONE_ONE')",
            name="ck_print_runs_lamination",
        ),
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    position: Mapped[int] = mapped_column(Integer)
    page_needed: Mapped[int] = mapped_column(Integer)
    press_sheet_id: Mapped[int] = mapped_column(ForeignKey("sheets.id"))
    edges_id: Mapped[int] = mapped_column(ForeignKey("edges.id"))
    chroma_id: Mapped[int | None] = mapped_column(
        ForeignKey("chroma.id"),
        nullable=True,
    )
    lamination: Mapped[str | None] = mapped_column(Text, nullable=True)


class PrintRunOperationRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Operation Row.
    """
    __tablename__ = "print_run_operations"
    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "print_run_id",
            "kind",
            name="uq_print_run_operations_kind",
        ),
        CheckConstraint("times >= 1", name="ck_print_run_operations_times"),
        ForeignKeyConstraint(
            ["order_id", "print_run_id"],
            ["print_runs.order_id", "print_runs.id"],
            ondelete="CASCADE",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    order_id: Mapped[int] = mapped_column(Integer)
    print_run_id: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(16))
    times: Mapped[int] = mapped_column(Integer)


class PrintRunPrintRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Print Row.
    """
    __tablename__ = "print_run_prints"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("print_run_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    printer_id: Mapped[int] = mapped_column(ForeignKey("printers.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("press_operators.id"))
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheets.id"))


class PrintRunLaminateRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Laminate Row.
    """
    __tablename__ = "print_run_laminates"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("print_run_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    laminator_id: Mapped[int] = mapped_column(ForeignKey("laminators.id"))
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("laminator_operators.id"))
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id"))


class PrintRunCutRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Cut Row.
    """
    __tablename__ = "print_run_cuts"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("print_run_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    cutter_id: Mapped[int] = mapped_column(ForeignKey("cutters.id"))
    operator_id: Mapped[int] = mapped_column(ForeignKey("cutter_operators.id"))


class PrintRunDieCutRow(Base):  # pylint: disable=too-few-public-methods
    """Print Run Die Cut Row.
    """
    __tablename__ = "print_run_die_cuts"

    operation_id: Mapped[int] = mapped_column(
        ForeignKey("print_run_operations.id", ondelete="CASCADE"),
        primary_key=True,
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("die_cutter_operators.id"))