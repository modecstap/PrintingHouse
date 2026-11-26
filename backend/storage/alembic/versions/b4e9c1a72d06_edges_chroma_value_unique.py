"""edges and chroma value unique constraints

Revision ID: b4e9c1a72d06
Revises: a8d2e5f71c09
Create Date: 2026-11-26 18:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b4e9c1a72d06"
down_revision: Union[str, Sequence[str], None] = "a8d2e5f71c09"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _count_duplicate_groups(
    connection: sa.Connection,
    *,
    table: str,
    columns: tuple[str, ...],
) -> int:
    cols = ", ".join(columns)
    return connection.execute(
        sa.text(
            f"""
            SELECT COUNT(*) FROM (
                SELECT {cols}, COUNT(*) AS n
                FROM {table}
                GROUP BY {cols}
                HAVING COUNT(*) > 1
            ) AS duplicate_groups
            """,
        ),
    ).scalar_one()


def upgrade() -> None:
    connection = op.get_bind()
    edges_dupes = _count_duplicate_groups(
        connection,
        table="edges",
        columns=("name", "bleeds", "spacing"),
    )
    if edges_dupes:
        raise RuntimeError(
            f"edges has {edges_dupes} duplicate value groups; "
            "resolve before adding uq_edges_name_bleeds_spacing",
        )
    chroma_dupes = _count_duplicate_groups(
        connection,
        table="chroma",
        columns=("name", "cyan", "magenta", "yellow", "black"),
    )
    if chroma_dupes:
        raise RuntimeError(
            f"chroma has {chroma_dupes} duplicate value groups; "
            "resolve before adding uq_chroma_name_cyan_magenta_yellow_black",
        )
    op.create_unique_constraint(
        "uq_edges_name_bleeds_spacing",
        "edges",
        ["name", "bleeds", "spacing"],
    )
    op.create_unique_constraint(
        "uq_chroma_name_cyan_magenta_yellow_black",
        "chroma",
        ["name", "cyan", "magenta", "yellow", "black"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_chroma_name_cyan_magenta_yellow_black",
        "chroma",
        type_="unique",
    )
    op.drop_constraint(
        "uq_edges_name_bleeds_spacing",
        "edges",
        type_="unique",
    )