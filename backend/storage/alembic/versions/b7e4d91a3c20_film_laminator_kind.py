"""film_laminator_kind

Revision ID: b7e4d91a3c20
Revises: f3a8c21d4e90
Create Date: 2026-12-06 17:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b7e4d91a3c20"
down_revision: Union[str, Sequence[str], None] = "f3a8c21d4e90"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("films", sa.Column("kind", sa.Text(), nullable=True))
    op.add_column("films", sa.Column("format_name", sa.Text(), nullable=True))
    op.add_column("films", sa.Column("format_width", sa.Integer(), nullable=True))
    op.add_column("films", sa.Column("format_height", sa.Integer(), nullable=True))
    op.execute(sa.text("UPDATE films SET kind = 'ROLL'"))
    op.alter_column("films", "kind", existing_type=sa.Text(), nullable=False)
    op.create_check_constraint(
        "ck_films_kind",
        "films",
        "kind IN ('ROLL', 'PACKET')",
    )
    op.create_check_constraint(
        "ck_films_format",
        "films",
        "(kind = 'ROLL' AND format_name IS NULL AND format_width IS NULL "
        "AND format_height IS NULL) OR "
        "(kind = 'PACKET' AND format_name IS NOT NULL "
        "AND format_width IS NOT NULL AND format_height IS NOT NULL "
        "AND format_width > 0 AND format_height > 0)",
    )

    op.add_column("laminators", sa.Column("kind", sa.Text(), nullable=True))
    op.execute(sa.text("UPDATE laminators SET kind = 'ROLL'"))
    op.alter_column("laminators", "kind", existing_type=sa.Text(), nullable=False)
    op.create_check_constraint(
        "ck_laminators_kind",
        "laminators",
        "kind IN ('ROLL', 'PACKET')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_laminators_kind", "laminators", type_="check")
    op.drop_column("laminators", "kind")

    op.drop_constraint("ck_films_format", "films", type_="check")
    op.drop_constraint("ck_films_kind", "films", type_="check")
    op.drop_column("films", "format_height")
    op.drop_column("films", "format_width")
    op.drop_column("films", "format_name")
    op.drop_column("films", "kind")