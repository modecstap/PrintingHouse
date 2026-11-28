"""SQL catalog seed and worked-run order samples for order contracts."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from sqlalchemy.orm import Session

from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.order.order import Order
from backend.new_core.values.percent import Percent
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.personal.cutter_operator_repository import (
    SqlCutterOperatorRepository,
)
from backend.storage.personal.die_cutter_operator_repository import (
    SqlDieCutterOperatorRepository,
)
from backend.storage.personal.laminator_operator_repository import (
    SqlLaminatorOperatorRepository,
)
from backend.storage.personal.press_operator_repository import SqlPressOperatorRepository
from backend.test.new_core.test_print_run import _RunPricingFixtures, build_worked_run
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.storage.helpers import content_from_run, make_order

__all__ = [
    "SEED_CHROMA",
    "SEED_EDGES",
    "build_contract_order",
    "persist_ctx_catalogs",
]

# Copied from backend/test/storage/catalog_insert.py defaults (no catalog_insert import).
SEED_EDGES = Edges(name="", bleeds=0, spacing=0)
SEED_CHROMA = Chroma(
    name="4+0",
    cyan=Percent(100),
    magenta=Percent(100),
    yellow=Percent(100),
    black=Percent(100),
)


def persist_ctx_catalogs(session: Session, ctx: _RunPricingFixtures) -> None:
    """Saves every entity from ``build_worked_run`` fixtures via SQL protocols.

    :param session: database session.
    :param ctx: in-memory fixture catalogs to mirror.
    """

    def wrap(repo_cls: type[Any]) -> CommitAfterMutation:
        return CommitAfterMutation(repo_cls(session), session)

    def save_map(
        repo_cls: type[Any],
        entities: Mapping[object, object],
    ) -> None:
        repo = wrap(repo_cls)
        for entity in entities.values():
            repo.save(entity)  # type: ignore[attr-defined]

    save_map(SqlPrinterRepository, ctx.printers)
    save_map(SqlPressOperatorRepository, ctx.press_operators)
    save_map(SqlLaminatorRepository, ctx.laminators)
    save_map(SqlLaminatorOperatorRepository, ctx.laminator_operators)
    save_map(SqlCutterRepository, ctx.cutters)
    save_map(SqlCutterOperatorRepository, ctx.cutter_operators)
    save_map(SqlDieCutterOperatorRepository, ctx.die_cut_operators)
    save_map(SqlFilmRepository, ctx.films)
    save_map(SqlSheetRepository, ctx.sheets)
    wrap(SqlEdgesRepository).new(SEED_EDGES)
    wrap(SqlChromaRepository).new(SEED_CHROMA)


def build_contract_order(
    order_id: int,
    *,
    count: int = 1,
    description: str = "",
) -> tuple[Order, _RunPricingFixtures]:
    """Builds the standard worked-run order used in contract tests.

    :param order_id: explicit order id for save/replace scenarios.
    :param count: order copy count on the content.
    :param description: order description text.

    :return: the order and fixture catalogs backing its graph.
    """
    run, _, _, _, ctx = build_worked_run()
    order = make_order(
        order_id,
        content_from_run(
            run,
            count=count,
            description=description,
            parts_markup=Percent(17),
        ),
    )
    return order, ctx