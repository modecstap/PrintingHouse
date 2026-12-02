"""SQL catalog seed and worked-run order samples for order contracts."""

from __future__ import annotations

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
from backend.storage.personal.cutter_operator_repository import SqlCutterOperatorRepository
from backend.storage.personal.die_cutter_operator_repository import SqlDieCutterOperatorRepository
from backend.storage.personal.laminator_operator_repository import SqlLaminatorOperatorRepository
from backend.storage.personal.press_operator_repository import SqlPressOperatorRepository
from backend.test.new_core.test_print_run import _RunPricingFixtures, build_worked_run
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.storage.helpers import content_from_run, make_order

__all__ = ["SEED_CHROMA", "SEED_EDGES", "build_contract_order", "persist_ctx_catalogs"]

SEED_EDGES = Edges(name="", bleeds=0, spacing=0)
SEED_CHROMA = Chroma(
    name="4+0",
    cyan=Percent(100),
    magenta=Percent(100),
    yellow=Percent(100),
    black=Percent(100),
)

_CTX_REPOS: tuple[type[Any], str] = (
    (SqlPrinterRepository, "printers"),
    (SqlPressOperatorRepository, "press_operators"),
    (SqlLaminatorRepository, "laminators"),
    (SqlLaminatorOperatorRepository, "laminator_operators"),
    (SqlCutterRepository, "cutters"),
    (SqlCutterOperatorRepository, "cutter_operators"),
    (SqlDieCutterOperatorRepository, "die_cut_operators"),
    (SqlFilmRepository, "films"),
    (SqlSheetRepository, "sheets"),
)


def persist_ctx_catalogs(session: Session, ctx: _RunPricingFixtures) -> None:
    """Mirrors ``build_worked_run`` catalogs into SQL via protocol ``save``/``new``."""
    for repo_cls, attr in _CTX_REPOS:
        repo = CommitAfterMutation(repo_cls(session), session)
        for entity in getattr(ctx, attr).values():
            repo.save(entity)  # type: ignore[attr-defined]
    CommitAfterMutation(SqlEdgesRepository(session), session).new(SEED_EDGES)
    CommitAfterMutation(SqlChromaRepository(session), session).new(SEED_CHROMA)


def build_contract_order(
    order_id: int,
    *,
    count: int = 1,
    description: str = "",
) -> tuple[Order, _RunPricingFixtures]:
    """One worked-run order with ``parts_markup=Percent(17)`` for contract tests."""
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(
        order_id,
        content_from_run(
            run,
            spec,
            count=count,
            description=description,
            parts_markup=Percent(17),
        ),
    )
    return order, ctx