"""film_coatings

Revision ID: f3a8c21d4e90
Revises: c40857a2cd81
Create Date: 2026-12-05 19:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f3a8c21d4e90"
down_revision: Union[str, Sequence[str], None] = "c40857a2cd81"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "coatings",
        sa.Column("id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_coatings_name"),
    )
    for seed_name in ("Матовая", "Глянцевая"):
        op.execute(
            sa.text(
                "INSERT INTO coatings (name) "
                "SELECT :name "
                "WHERE NOT EXISTS ("
                "SELECT 1 FROM coatings WHERE name = :name"
                ")",
            ).bindparams(name=seed_name),
        )
    op.add_column(
        "films",
        sa.Column("coating_id", sa.Integer(), nullable=True),
    )
    op.execute(
        sa.text(
            "UPDATE films SET coating_id = ("
            "SELECT id FROM coatings WHERE name = 'Матовая'"
            ")",
        ),
    )
    op.alter_column(
        "films",
        "coating_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_foreign_key(
        "fk_films_coating_id_coatings",
        "films",
        "coatings",
        ["coating_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_films_coating_id_coatings",
        "films",
        type_="foreignkey",
    )
    op.drop_column("films", "coating_id")
    op.drop_table("coatings")