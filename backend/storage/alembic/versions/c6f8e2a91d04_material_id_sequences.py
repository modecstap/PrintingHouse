"""material id sequences

Revision ID: c6f8e2a91d04
Revises: b4e9c1a72d06
Create Date: 2026-11-28 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "c6f8e2a91d04"
down_revision: Union[str, Sequence[str], None] = "b4e9c1a72d06"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_MATERIAL_SEQUENCES: tuple[tuple[str, str], ...] = (
    ("films", "film_id_seq"),
    ("sheets", "sheet_id_seq"),
    ("springs", "spring_id_seq"),
)


def upgrade() -> None:
    for table, seq in _MATERIAL_SEQUENCES:
        op.execute(
            sa.text(
                f"ALTER TABLE {table} ALTER COLUMN id DROP IDENTITY IF EXISTS"
            ),
        )
        op.execute(
            sa.text(
                f"CREATE SEQUENCE {seq} "
                "START WITH 0 INCREMENT BY 1 MINVALUE 0"
            ),
        )
        op.execute(
            sa.text(
                f"""
                SELECT setval(
                    '{seq}',
                    COALESCE((SELECT MAX(id) FROM {table}), 0),
                    (SELECT MAX(id) FROM {table}) IS NOT NULL
                )
                """
            ),
        )


def downgrade() -> None:
    for _, seq in reversed(_MATERIAL_SEQUENCES):
        op.execute(sa.text(f"DROP SEQUENCE IF EXISTS {seq}"))