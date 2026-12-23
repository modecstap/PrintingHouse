"""Shared fixtures for catalog-on-save storage and HTTP tests."""

from __future__ import annotations

from dataclasses import replace

from sqlalchemy.orm import Session

from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.format import Format
from backend.new_core.materials.sheet import SheetCatalog
from backend.new_core.materials.sheet.factory import SheetFactory
from backend.new_core.values.percent import Percent
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.test.new_core.test_print_run import _RunPricingFixtures, build_worked_run
from backend.test.storage.catalog_insert import (
    DEFAULT_CHROMA,
    DEFAULT_EDGES,
    _insert_catalog_map,
    insert_chroma,
    insert_cutter,
    insert_cutter_operator,
    insert_die_cutter_operator,
    insert_edges,
    insert_film,
    insert_laminator,
    insert_laminator_operator,
    insert_press_operator,
    insert_printer,
)
from backend.test.storage.helpers import product_from_run

__all__ = [
    "NEW_FORMAT",
    "NEW_CHROMA",
    "NEW_EDGES",
    "EMPTY_NAME_FORMAT",
    "count_matching_formats",
    "persist_ctx_without_sheets",
    "sheet_catalog",
    "worked_prepared",
]

NEW_FORMAT = Format("catalog-fmt", 155, 211)
NEW_CHROMA = Chroma(
    name="2+2",
    cyan=Percent(50),
    magenta=Percent(50),
    yellow=Percent(0),
    black=Percent(0),
)
NEW_EDGES = Edges(name="wide", bleeds=2, spacing=3)
EMPTY_NAME_FORMAT = Format("", 88, 99)


def persist_ctx_without_sheets(session: Session, ctx: _RunPricingFixtures) -> None:
    """Mirrors worked-run catalogs into SQL except press sheets."""
    from backend.new_core.coating import CoatingAlreadyExists
    from backend.storage.coating.coating_repository import SqlCoatingRepository

    _insert_catalog_map(session, ctx.printers, insert_printer)
    _insert_catalog_map(session, ctx.press_operators, insert_press_operator)
    _insert_catalog_map(session, ctx.laminators, insert_laminator)
    _insert_catalog_map(session, ctx.laminator_operators, insert_laminator_operator)
    _insert_catalog_map(session, ctx.cutters, insert_cutter)
    _insert_catalog_map(session, ctx.cutter_operators, insert_cutter_operator)
    _insert_catalog_map(session, ctx.die_cut_operators, insert_die_cutter_operator)
    coatings_repo = SqlCoatingRepository(session)
    seen_coating_names: set[str] = set()
    for film in ctx.films.values():
        name = film.coating.name
        if name in seen_coating_names:
            continue
        try:
            coatings_repo.new(film.coating)
        except CoatingAlreadyExists:
            pass
        seen_coating_names.add(name)
    _insert_catalog_map(session, ctx.films, insert_film)
    insert_edges(session, DEFAULT_EDGES)
    insert_chroma(session, DEFAULT_CHROMA)
    session.flush()
    session.commit()


def count_matching_formats(session: Session, fmt: Format) -> int:
    return sum(1 for row in SqlFormatRepository(session).all() if row == fmt)


def count_matching_chroma(session: Session, chroma: Chroma) -> int:
    return sum(1 for row in SqlChromaRepository(session).all() if row == chroma)


def count_matching_edges(session: Session, edges: Edges) -> int:
    return sum(1 for row in SqlEdgesRepository(session).all() if row == edges)


def sheet_catalog(session: Session) -> SheetCatalog:
    sheets = SqlSheetRepository(session)
    return SheetCatalog(sheets, SheetFactory(sheets))


def worked_prepared(**spec_overrides: object):
    run, _, _, _, ctx, spec = build_worked_run()
    if spec_overrides:
        spec = replace(spec, **spec_overrides)  # type: ignore[arg-type]
    prepared = product_from_run(run, spec)
    return run, ctx, spec, prepared