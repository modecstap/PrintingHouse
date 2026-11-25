"""springs catalog table

Revision ID: d5a1c3e92f04
Revises: c3b7d2e84f11
Create Date: 2026-11-25 14:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "d5a1c3e92f04"
down_revision: Union[str, Sequence[str], None] = "c3b7d2e84f11"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_MONEY = sa.Numeric(precision=18, scale=4)

_SPRING_KIND_CHECK = "kind IN ('BOBBIN', 'STRIP')"
_SPRING_LENGTH_CHECK = (
    "(kind = 'BOBBIN' AND length IS NULL) OR "
    "(kind = 'STRIP' AND length IS NOT NULL AND length > 0)"
)


def upgrade() -> None:
    op.create_table(
        "springs",
        sa.Column("id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("price", _MONEY, nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("length", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(_SPRING_KIND_CHECK, name="ck_springs_kind"),
        sa.CheckConstraint(_SPRING_LENGTH_CHECK, name="ck_springs_length"),
    )


def downgrade() -> None:
    op.drop_table("springs")