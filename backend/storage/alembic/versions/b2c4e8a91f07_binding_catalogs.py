"""binding catalogs

Revision ID: b2c4e8a91f07
Revises: a3d7e1f94b08
Create Date: 2026-11-30 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b2c4e8a91f07"
down_revision: Union[str, Sequence[str], None] = "a3d7e1f94b08"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_MONEY = sa.Numeric(precision=18, scale=4)

_CATALOG_TABLES: tuple[tuple[str, str, str], ...] = (
    ("staples", "staple_id_seq", "price"),
    ("glues", "glue_id_seq", "price"),
    ("staple_binders", "staple_binder_id_seq", "startup"),
    ("glue_binders", "glue_binder_id_seq", "startup"),
    ("spiral_binders", "spiral_binder_id_seq", "startup"),
    ("staple_operators", "staple_operator_id_seq", "salary_by_operation"),
    ("glue_operators", "glue_operator_id_seq", "salary_by_operation"),
    ("spiral_operators", "spiral_operator_id_seq", "salary_by_operation"),
)


def upgrade() -> None:
    for table, seq, money_col in _CATALOG_TABLES:
        op.create_table(
            table,
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column(money_col, _MONEY, nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.execute(
            sa.text(
                f"CREATE SEQUENCE {seq} "
                "START WITH 0 INCREMENT BY 1 MINVALUE 0"
            ),
        )


def downgrade() -> None:
    for table, seq, _ in reversed(_CATALOG_TABLES):
        op.execute(sa.text(f"DROP SEQUENCE IF EXISTS {seq}"))
        op.drop_table(table)