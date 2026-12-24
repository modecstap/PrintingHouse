"""Catalog rows created during order and sheet writes."""

from __future__ import annotations

from dataclasses import replace

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.chroma import ChromaNotFound
from backend.new_core.edges import EdgesNotFound
from backend.new_core.format import Format, FormatNotFound
from backend.new_core.materials.sheet import Sheet, SheetID, SheetIdOccupied
from backend.storage.chroma import SqlChromaRepository
from backend.storage.database import Database
from backend.storage.edges import SqlEdgesRepository
from backend.storage.format import SqlFormatRepository
from backend.storage.materials.sheet import SqlSheetRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.repository_contracts.order_seed import (
    persist_ctx_catalogs,
    persist_page_spec_catalogs,
)
from backend.test.storage.catalog_on_save_support import (
    EMPTY_NAME_FORMAT,
    NEW_CHROMA,
    NEW_EDGES,
    NEW_FORMAT,
    count_matching_chroma,
    count_matching_edges,
    count_matching_formats,
    persist_ctx_without_sheets,
    sheet_catalog,
    worked_prepared,
)
from backend.test.storage.helpers import content_from_run, product_from_run
from backend.test.storage.test_order_commit import _order_service

__all__ = [
    "test_save_adds_missing_format_and_second_save_does_not_duplicate",
    "test_replace_adds_missing_chroma_without_duplicate",
    "test_save_adds_missing_edges",
    "test_save_accepts_empty_format_name_on_page_target",
    "test_sheet_create_and_replace_add_format_once",
    "test_quote_does_not_insert_uncatalogued_page_values",
    "test_saved_print_runs_match_page_chroma_and_edges",
    "test_failed_order_save_rolls_back_new_format",
    "test_failed_sheet_save_rolls_back_new_format",
    "test_failed_order_replace_rolls_back_new_catalog_value",
    "test_failed_sheet_replace_rolls_back_new_catalog_value",
]


def test_save_adds_missing_format_and_second_save_does_not_duplicate(
    db_session: Session,
) -> None:
    """Save rejects an uncatalogued page format and does not grow the catalog."""
    _, ctx, _, prepared = worked_prepared(target=NEW_FORMAT)
    persist_ctx_catalogs(db_session, ctx)
    service = _order_service(db_session)
    assert count_matching_formats(db_session, NEW_FORMAT) == 0

    with pytest.raises(FormatNotFound):
        service.save(prepared.product, prepared.productions, count=1)

    db_session.rollback()
    assert count_matching_formats(db_session, NEW_FORMAT) == 0


def test_replace_adds_missing_chroma_without_duplicate(db_session: Session) -> None:
    """Replace rejects uncatalogued chroma and leaves the catalog unchanged."""
    _, ctx, spec, prepared = worked_prepared()
    persist_ctx_catalogs(db_session, ctx)
    service = _order_service(db_session)
    order_id = service.save(prepared.product, prepared.productions, count=1)
    db_session.commit()
    assert count_matching_chroma(db_session, NEW_CHROMA) == 0

    new_spec = replace(spec, chroma=NEW_CHROMA)
    run, _, _, _, _, _ = build_worked_run()
    content = content_from_run(run, new_spec, count=2)
    with pytest.raises(ChromaNotFound):
        service.replace(order_id, content)

    db_session.rollback()
    assert count_matching_chroma(db_session, NEW_CHROMA) == 0


def test_save_adds_missing_edges(db_session: Session) -> None:
    """Save rejects uncatalogued edges and does not grow the catalog."""
    _, ctx, _, prepared = worked_prepared(edges=NEW_EDGES)
    persist_ctx_catalogs(db_session, ctx)
    assert count_matching_edges(db_session, NEW_EDGES) == 0

    with pytest.raises(EdgesNotFound):
        _order_service(db_session).save(prepared.product, prepared.productions, count=1)

    db_session.rollback()
    assert count_matching_edges(db_session, NEW_EDGES) == 0


def test_save_accepts_empty_format_name_on_page_target(db_session: Session) -> None:
    """Empty format name is allowed only when that triple is already catalogued."""
    _, ctx, spec, prepared = worked_prepared(target=EMPTY_NAME_FORMAT)
    persist_ctx_catalogs(db_session, ctx)
    with pytest.raises(FormatNotFound):
        _order_service(db_session).save(prepared.product, prepared.productions, count=1)
    db_session.rollback()

    persist_page_spec_catalogs(db_session, spec)
    _order_service(db_session).save(prepared.product, prepared.productions, count=1)
    db_session.commit()
    assert EMPTY_NAME_FORMAT in SqlFormatRepository(db_session).all()


def test_sheet_create_and_replace_add_format_once(db_session: Session) -> None:
    """Sheet create and replace each find_or_add the format without duplicates."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    seed_sheet = next(iter(ctx.sheets.values()))
    paper = seed_sheet.paper
    sheet_format = Format("sheet-only", 320, 450)
    catalog = sheet_catalog(db_session)
    assert count_matching_formats(db_session, sheet_format) == 0

    sheet_id = catalog.create_sheet(paper, sheet_format)
    db_session.commit()
    assert count_matching_formats(db_session, sheet_format) == 1

    sheets_repo = SqlSheetRepository(db_session)
    occupied = {sheet.id.value for sheet in sheets_repo.take_all()}
    second_id = SheetID(max(occupied, default=-1) + 1)
    sheets_repo.save(Sheet(id=second_id, paper=paper, format=sheet_format))
    db_session.commit()
    assert count_matching_formats(db_session, sheet_format) == 1

    replacement = Format("sheet-replaced", 333, 444)
    assert count_matching_formats(db_session, replacement) == 0
    catalog.replace_sheet(
        Sheet(id=sheet_id, paper=paper, format=replacement),
    )
    db_session.commit()
    assert count_matching_formats(db_session, replacement) == 1
    catalog.replace_sheet(
        Sheet(id=sheet_id, paper=paper, format=replacement),
    )
    db_session.commit()
    assert count_matching_formats(db_session, replacement) == 1


def test_quote_does_not_insert_uncatalogued_page_values(db_session: Session) -> None:
    """Quote succeeds and leaves format, chroma, and edges catalogs unchanged."""
    run, _, _, _, ctx, spec = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    new_spec = replace(
        spec,
        target=NEW_FORMAT,
        chroma=NEW_CHROMA,
        edges=NEW_EDGES,
    )
    prepared = product_from_run(run, new_spec)
    formats_before = SqlFormatRepository(db_session).all()
    chroma_before = SqlChromaRepository(db_session).all()
    edges_before = SqlEdgesRepository(db_session).all()

    _order_service(db_session).quote(
        prepared.product,
        prepared.productions,
        count=1,
    )

    assert SqlFormatRepository(db_session).all() == formats_before
    assert SqlChromaRepository(db_session).all() == chroma_before
    assert SqlEdgesRepository(db_session).all() == edges_before


def test_saved_print_runs_match_page_chroma_and_edges(db_session: Session) -> None:
    """Stored print runs reload with page chroma and imposition edges."""
    _, ctx, spec, prepared = worked_prepared(chroma=NEW_CHROMA, edges=NEW_EDGES)
    persist_ctx_catalogs(db_session, ctx)
    persist_page_spec_catalogs(db_session, spec)
    order_id = _order_service(db_session).save(
        prepared.product,
        prepared.productions,
        count=1,
    )
    db_session.commit()
    loaded = SqlOrderRepository(db_session).take(order_id)
    page_spec = next(iter(loaded.product.pages.keys()))
    run = loaded.print_runs[0]
    assert run.chroma == page_spec.chroma
    assert run.imposition.edges == page_spec.edges


def test_failed_order_save_rolls_back_new_format(
    db_session: Session,
    ph_database: Database,
) -> None:
    """A failed order save does not keep catalog rows for uncatalogued page values."""
    from backend.new_core.materials.sheet import SheetNotFound

    run, _, _, _, ctx, spec = build_worked_run()
    new_spec = replace(spec, target=NEW_FORMAT)
    prepared = product_from_run(run, new_spec)
    persist_ctx_without_sheets(db_session, ctx)
    service = _order_service(db_session)

    with pytest.raises(SheetNotFound):
        service.save(prepared.product, prepared.productions, count=1)

    db_session.rollback()
    other = ph_database.session_factory()
    try:
        assert SqlOrderRepository(other).take_latest(10) == ()
        assert count_matching_formats(other, NEW_FORMAT) == 0
    finally:
        other.close()


def test_failed_sheet_save_rolls_back_new_format(
    db_session: Session,
    ph_database: Database,
) -> None:
    """Occupied sheet id rolls back a format introduced by find_or_add."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    seed_sheet = next(iter(ctx.sheets.values()))
    sheet_format = Format("rollback-sheet", 100, 200)
    repo = SqlSheetRepository(db_session)

    with pytest.raises(SheetIdOccupied):
        repo.save(
            Sheet(id=seed_sheet.id, paper=seed_sheet.paper, format=sheet_format),
        )

    db_session.rollback()
    other = ph_database.session_factory()
    try:
        assert count_matching_formats(other, sheet_format) == 0
    finally:
        other.close()


def test_failed_order_replace_rolls_back_new_catalog_value(
    db_session: Session,
    ph_database: Database,
) -> None:
    """Replace with uncatalogued chroma leaves the order and catalog unchanged."""
    _, ctx, spec, prepared = worked_prepared()
    persist_ctx_catalogs(db_session, ctx)
    service = _order_service(db_session)
    order_id = service.save(prepared.product, prepared.productions, count=1)
    db_session.commit()

    new_spec = replace(spec, chroma=NEW_CHROMA)
    run, _, _, _, _, _ = build_worked_run()
    content = content_from_run(run, new_spec, count=1)
    with pytest.raises(ChromaNotFound):
        service.replace(order_id, content)

    db_session.rollback()
    other = ph_database.session_factory()
    try:
        assert count_matching_chroma(other, NEW_CHROMA) == 0
        stored = SqlOrderRepository(other).take(order_id)
        assert stored.product.pages[spec] == prepared.product.pages[spec]
    finally:
        other.close()


def test_failed_sheet_replace_rolls_back_new_catalog_value(
    db_session: Session,
    ph_database: Database,
) -> None:
    """Rollback after sheet replace drops a format row only that replace would add."""
    _, _, _, _, ctx, _ = build_worked_run()
    persist_ctx_catalogs(db_session, ctx)
    seed_sheet = next(iter(ctx.sheets.values()))
    paper = seed_sheet.paper
    original_format = seed_sheet.format
    replacement = Format("sheet-replace-rollback", 333, 444)
    catalog = sheet_catalog(db_session)
    assert count_matching_formats(db_session, replacement) == 0

    catalog.replace_sheet(
        Sheet(id=seed_sheet.id, paper=paper, format=replacement),
    )
    db_session.rollback()

    other = ph_database.session_factory()
    try:
        assert count_matching_formats(other, replacement) == 0
        stored = SqlSheetRepository(other).take(seed_sheet.id)
        assert stored.format == original_format
    finally:
        other.close()