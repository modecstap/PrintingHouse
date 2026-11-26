"""formats catalog

Revision ID: a8d2e5f71c09
Revises: e2f8b4c61a05
Create Date: 2026-11-26 12:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a8d2e5f71c09"
down_revision: Union[str, Sequence[str], None] = "e2f8b4c61a05"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _abort_if_null(
    connection: sa.Connection,
    *,
    column: str,
    table: str,
) -> None:
    count = connection.execute(
        sa.text(
            f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL",
        ),
    ).scalar_one()
    if count:
        raise RuntimeError(
            f"{table}.{column} has {count} rows that could not be migrated",
        )


def upgrade() -> None:
    op.create_table(
        "formats",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(always=False),
            nullable=False,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "name",
            "height",
            "width",
            name="uq_formats_name_height_width",
        ),
    )
    op.add_column("sheets", sa.Column("format_id", sa.Integer(), nullable=True))
    op.add_column("parts", sa.Column("format_id", sa.Integer(), nullable=True))
    op.execute(
        sa.text(
            """
            INSERT INTO formats (name, height, width)
            SELECT format_name, format_height, format_width FROM sheets
            UNION
            SELECT target_name, target_height, target_width FROM parts
            """,
        ),
    )
    op.execute(
        sa.text(
            """
            UPDATE sheets AS s
            SET format_id = f.id
            FROM formats AS f
            WHERE f.name = s.format_name
              AND f.height = s.format_height
              AND f.width = s.format_width
            """,
        ),
    )
    op.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET format_id = f.id
            FROM formats AS f
            WHERE f.name = p.target_name
              AND f.height = p.target_height
              AND f.width = p.target_width
            """,
        ),
    )
    connection = op.get_bind()
    _abort_if_null(connection, table="sheets", column="format_id")
    _abort_if_null(connection, table="parts", column="format_id")
    op.alter_column("sheets", "format_id", nullable=False)
    op.alter_column("parts", "format_id", nullable=False)
    op.create_foreign_key(
        "sheets_format_id_fkey",
        "sheets",
        "formats",
        ["format_id"],
        ["id"],
    )
    op.create_foreign_key(
        "parts_format_id_fkey",
        "parts",
        "formats",
        ["format_id"],
        ["id"],
    )
    op.drop_column("sheets", "format_width")
    op.drop_column("sheets", "format_height")
    op.drop_column("sheets", "format_name")
    op.drop_column("parts", "target_width")
    op.drop_column("parts", "target_height")
    op.drop_column("parts", "target_name")


def downgrade() -> None:
    op.add_column(
        "parts",
        sa.Column("target_name", sa.Text(), nullable=True),
    )
    op.add_column(
        "parts",
        sa.Column("target_height", sa.Integer(), nullable=True),
    )
    op.add_column(
        "parts",
        sa.Column("target_width", sa.Integer(), nullable=True),
    )
    op.add_column(
        "sheets",
        sa.Column("format_name", sa.Text(), nullable=True),
    )
    op.add_column(
        "sheets",
        sa.Column("format_height", sa.Integer(), nullable=True),
    )
    op.add_column(
        "sheets",
        sa.Column("format_width", sa.Integer(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            UPDATE parts AS p
            SET target_name = f.name,
                target_height = f.height,
                target_width = f.width
            FROM formats AS f
            WHERE p.format_id = f.id
            """,
        ),
    )
    op.execute(
        sa.text(
            """
            UPDATE sheets AS s
            SET format_name = f.name,
                format_height = f.height,
                format_width = f.width
            FROM formats AS f
            WHERE s.format_id = f.id
            """,
        ),
    )
    op.alter_column("parts", "target_name", nullable=False)
    op.alter_column("parts", "target_height", nullable=False)
    op.alter_column("parts", "target_width", nullable=False)
    op.alter_column("sheets", "format_name", nullable=False)
    op.alter_column("sheets", "format_height", nullable=False)
    op.alter_column("sheets", "format_width", nullable=False)
    op.drop_constraint("parts_format_id_fkey", "parts", type_="foreignkey")
    op.drop_constraint("sheets_format_id_fkey", "sheets", type_="foreignkey")
    op.drop_column("parts", "format_id")
    op.drop_column("sheets", "format_id")
    op.drop_table("formats")