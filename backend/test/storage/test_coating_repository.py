"""SQL coating repository: delete when referenced by a film."""

from __future__ import annotations

from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.coating import Coating, CoatingInUse
from backend.storage.coating import CoatingRow, SqlCoatingRepository
from backend.storage.materials.film import FilmRow


def test_delete_coating_in_use_by_film_raises_coating_in_use(
    db_session: Session,
) -> None:
    """Deleting a coating referenced by a film raises ``CoatingInUse``.

    :param db_session: clean PostgreSQL session.
    """
    coatings = SqlCoatingRepository(db_session)
    coating = Coating("Матовая")
    coatings.new(coating)
    row = db_session.execute(
        select(CoatingRow).where(CoatingRow.name == coating.name),
    ).scalar_one()
    db_session.add(
        FilmRow(
            id=1,
            name="test film",
            price=Decimal("10.0000"),
            density=25,
            coating_id=row.id,
            kind="ROLL",
        ),
    )
    db_session.flush()

    with pytest.raises(CoatingInUse):
        coatings.delete(coating)


def test_delete_coating_in_use_rollback_leaves_row(db_session: Session) -> None:
    """After CoatingInUse, rollback keeps the coating in the catalog.

    :param db_session: clean PostgreSQL session.
    """
    coatings = SqlCoatingRepository(db_session)
    coating = Coating("Матовая")
    coatings.new(coating)
    row = db_session.execute(
        select(CoatingRow).where(CoatingRow.name == coating.name),
    ).scalar_one()
    db_session.add(
        FilmRow(
            id=1,
            name="test film",
            price=Decimal("10.0000"),
            density=25,
            coating_id=row.id,
            kind="ROLL",
        ),
    )
    db_session.flush()
    db_session.commit()

    with pytest.raises(CoatingInUse):
        coatings.delete(coating)
    db_session.rollback()
    assert coating in coatings.all()