"""Maps order product pages to ``order_pages`` rows."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.new_core.materials.film import FilmID
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.product import Lamination, PageSpecification
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.order.tables import OrderPageRow


__all__ = [
    "load_order_pages",
    "persist_order_page",
]


def load_order_pages(
        session: Session,
        order_id: int,
) -> tuple[dict[PageSpecification, int], list[PageSpecification]]:
    """Loads product pages for an order in storage position order.

    :param session: database session.
    :param order_id: stored order id.

    :return: pages map and specifications ordered by ``position``.
    """
    stmt = (
        select(OrderPageRow)
        .where(OrderPageRow.order_id == order_id)
        .order_by(OrderPageRow.position)
    )
    rows = session.execute(stmt).scalars().all()
    pages: dict[PageSpecification, int] = {}
    specs_by_position: list[PageSpecification] = []
    for row in rows:
        spec = _specification_from_row(session, row)
        pages[spec] = row.count
        specs_by_position.append(spec)
    return pages, specs_by_position


def persist_order_page(
        session: Session,
        order_id: int,
        position: int,
        specification: PageSpecification,
        count: int,
) -> None:
    """Writes one product page row.

    :param session: database session.
    :param order_id: stored order id.
    :param position: zero-based page index on the order.
    :param specification: the page specification.
    :param count: how many of this page are in one product.
    """
    spec = specification
    session.add(
        OrderPageRow(
            order_id=order_id,
            position=position,
            count=count,
            format_id=SqlFormatRepository(session).find_or_add(spec.target),
            paper_type=spec.paper_type.value,
            paper_density=spec.paper_density.value,
            chroma_id=SqlChromaRepository(session).find_or_add(spec.chroma),
            lamination=spec.lamination.name,
            film_id=spec.film_id.value if spec.film_id is not None else None,
            die_cut=spec.die_cut,
            edges_id=SqlEdgesRepository(session).find_or_add(spec.edges),
        ),
    )


def _specification_from_row(
        session: Session,
        row: OrderPageRow,
) -> PageSpecification:
    """Builds a page specification from a stored row.

    :param session: database session.
    :param row: the stored page row.

    :return: the PageSpecification result.
    """
    film_id = FilmID(row.film_id) if row.film_id is not None else None
    return PageSpecification(
        target=SqlFormatRepository(session).format_from_row_id(row.format_id),
        paper_type=PaperType(row.paper_type),
        paper_density=PaperDensity(row.paper_density),
        chroma=SqlChromaRepository(session).chroma_from_row_id(row.chroma_id),
        lamination=Lamination[row.lamination],
        film_id=film_id,
        die_cut=row.die_cut,
        edges=SqlEdgesRepository(session).edges_from_row_id(row.edges_id),
    )