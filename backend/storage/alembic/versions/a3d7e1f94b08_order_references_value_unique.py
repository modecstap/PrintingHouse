"""order references value unique constraint

Revision ID: a3d7e1f94b08
Revises: c6f8e2a91d04
Create Date: 2026-11-28 14:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a3d7e1f94b08"
down_revision: Union[str, Sequence[str], None] = "c6f8e2a91d04"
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
    dupes = _count_duplicate_groups(
        connection,
        table="order_references",
        columns=("name", "description", "order_id"),
    )
    if dupes:
        raise RuntimeError(
            f"order_references has {dupes} duplicate value groups; "
            "resolve before adding uq_order_references_name_description_order_id",
        )
    op.create_unique_constraint(
        "uq_order_references_name_description_order_id",
        "order_references",
        ["name", "description", "order_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_order_references_name_description_order_id",
        "order_references",
        type_="unique",
    )