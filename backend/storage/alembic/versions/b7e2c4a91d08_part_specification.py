"""part specification columns; print and laminate subtypes shrink

Revision ID: b7e2c4a91d08
Revises: c2d5e8f91a07
Create Date: 2026-11-19 18:50:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b7e2c4a91d08"
down_revision: Union[str, Sequence[str], None] = "c2d5e8f91a07"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _reject_inconsistent_parts(connection: sa.Connection) -> None:
    """Stops upgrade when a stored part cannot become a specification.

    :param connection: the connection.

    :raises RuntimeError: when a part has no print, more than one print,
        or more than one laminate, cut, or die cut.
    """
    rows = connection.execute(
        sa.text(
            """
            SELECT p.id,
                   COUNT(*) FILTER (WHERE po.kind = 'print') AS prints,
                   COUNT(*) FILTER (WHERE po.kind = 'laminate') AS laminates,
                   COUNT(*) FILTER (WHERE po.kind = 'cut') AS cuts,
                   COUNT(*) FILTER (WHERE po.kind = 'die_cut') AS die_cuts
            FROM parts p
            LEFT JOIN part_operations po ON po.part_id = p.id
            GROUP BY p.id
            """
        )
    )
    for part_id, prints, laminates, cuts, die_cuts in rows:
        reasons: list[str] = []
        if prints == 0:
            reasons.append("нет печати")
        elif prints > 1:
            reasons.append(f"печатей больше одной, печатей={prints}")
        if laminates > 1:
            reasons.append(f"ламинаций больше одной, ламинаций={laminates}")
        if cuts > 1:
            reasons.append(f"резок больше одной, резок={cuts}")
        if die_cuts > 1:
            reasons.append(f"высечек больше одной, высечек={die_cuts}")
        if reasons:
            raise RuntimeError(
                f"part id={part_id}: {'; '.join(reasons)}",
            )


def upgrade() -> None:
    """Upgrade schema."""
    connection = op.get_bind()
    _reject_inconsistent_parts(connection)

    op.add_column("parts", sa.Column("paper_type", sa.Text(), nullable=True))
    op.add_column(
        "parts",
        sa.Column("paper_density", sa.Integer(), nullable=True),
    )
    op.add_column(
        "parts",
        sa.Column("chroma_id", sa.Integer(), nullable=True),
    )
    op.add_column("parts", sa.Column("lamination", sa.Text(), nullable=True))
    op.add_column("parts", sa.Column("film_id", sa.Integer(), nullable=True))
    op.add_column("parts", sa.Column("die_cut", sa.Boolean(), nullable=True))

    connection.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET paper_type = s.paper_name,
                paper_density = s.paper_density
            FROM sheets AS s
            WHERE s.id = p.sheet_id
            """
        )
    )
    connection.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET chroma_id = pp.chroma_id
            FROM part_operations AS po
            JOIN part_prints AS pp ON pp.operation_id = po.id
            WHERE po.part_id = p.id AND po.kind = 'print'
            """
        )
    )
    connection.execute(
        sa.text(
            """
            UPDATE parts
            SET lamination = 'DONT', film_id = NULL
            WHERE id NOT IN (
                SELECT part_id FROM part_operations WHERE kind = 'laminate'
            )
            """
        )
    )
    connection.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET lamination = pl.lamination,
                film_id = pl.film_id
            FROM part_operations AS po
            JOIN part_laminates AS pl ON pl.operation_id = po.id
            WHERE po.part_id = p.id AND po.kind = 'laminate'
            """
        )
    )
    connection.execute(
        sa.text(
            """
            UPDATE parts
            SET film_id = NULL
            WHERE lamination = 'DONT'
            """
        )
    )
    connection.execute(
        sa.text(
            """
            DELETE FROM part_operations AS po
            USING parts AS p
            WHERE po.part_id = p.id
              AND po.kind = 'laminate'
              AND p.lamination = 'DONT'
            """
        )
    )
    connection.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET die_cut = EXISTS (
                SELECT 1
                FROM part_operations AS po
                WHERE po.part_id = p.id AND po.kind = 'die_cut'
            )
            """
        )
    )

    op.alter_column("parts", "paper_type", nullable=False)
    op.alter_column("parts", "paper_density", nullable=False)
    op.alter_column("parts", "chroma_id", nullable=False)
    op.alter_column("parts", "lamination", nullable=False)
    op.alter_column("parts", "die_cut", nullable=False)
    op.create_foreign_key(
        "parts_chroma_id_fkey",
        "parts",
        "chroma",
        ["chroma_id"],
        ["id"],
    )
    op.create_foreign_key(
        "parts_film_id_fkey",
        "parts",
        "films",
        ["film_id"],
        ["id"],
    )
    op.create_check_constraint(
        "ck_parts_lamination",
        "parts",
        "lamination IN ('DONT', 'ONE_ZERO', 'ONE_ONE')",
    )
    op.create_check_constraint(
        "ck_parts_film_for_lamination",
        "parts",
        "(lamination = 'DONT' AND film_id IS NULL) OR "
        "(lamination IN ('ONE_ZERO', 'ONE_ONE') AND film_id IS NOT NULL)",
    )

    op.drop_constraint(
        "part_prints_chroma_id_fkey",
        "part_prints",
        type_="foreignkey",
    )
    op.drop_column("part_prints", "chroma_id")
    op.drop_constraint(
        "part_laminates_film_id_fkey",
        "part_laminates",
        type_="foreignkey",
    )
    op.drop_column("part_laminates", "lamination")
    op.drop_column("part_laminates", "film_id")
    op.create_unique_constraint(
        "uq_part_operations_part_id_kind",
        "part_operations",
        ["part_id", "kind"],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "uq_part_operations_part_id_kind",
        "part_operations",
        type_="unique",
    )
    op.add_column(
        "part_prints",
        sa.Column("chroma_id", sa.Integer(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            UPDATE part_prints AS pp
            SET chroma_id = p.chroma_id
            FROM part_operations AS po
            JOIN parts AS p ON p.id = po.part_id
            WHERE pp.operation_id = po.id AND po.kind = 'print'
            """
        )
    )
    op.alter_column("part_prints", "chroma_id", nullable=False)
    op.create_foreign_key(
        "part_prints_chroma_id_fkey",
        "part_prints",
        "chroma",
        ["chroma_id"],
        ["id"],
    )

    op.add_column(
        "part_laminates",
        sa.Column("lamination", sa.Text(), nullable=True),
    )
    op.add_column(
        "part_laminates",
        sa.Column("film_id", sa.Integer(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            UPDATE part_laminates AS pl
            SET lamination = p.lamination,
                film_id = p.film_id
            FROM part_operations AS po
            JOIN parts AS p ON p.id = po.part_id
            WHERE pl.operation_id = po.id AND po.kind = 'laminate'
            """
        )
    )
    op.alter_column("part_laminates", "lamination", nullable=False)
    op.alter_column("part_laminates", "film_id", nullable=False)
    op.create_foreign_key(
        "part_laminates_film_id_fkey",
        "part_laminates",
        "films",
        ["film_id"],
        ["id"],
    )

    op.drop_constraint(
        "ck_parts_film_for_lamination",
        "parts",
        type_="check",
    )
    op.drop_constraint("ck_parts_lamination", "parts", type_="check")
    op.drop_constraint("parts_film_id_fkey", "parts", type_="foreignkey")
    op.drop_constraint("parts_chroma_id_fkey", "parts", type_="foreignkey")
    op.drop_column("parts", "die_cut")
    op.drop_column("parts", "film_id")
    op.drop_column("parts", "lamination")
    op.drop_column("parts", "chroma_id")
    op.drop_column("parts", "paper_density")
    op.drop_column("parts", "paper_type")
