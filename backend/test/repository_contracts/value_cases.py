"""Frozen value samples and repo factories for ValueRepository contracts."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Literal, TypeVar

import pytest
from sqlalchemy.orm import Session

from backend.new_core.chroma import Chroma
from backend.new_core.chroma_repository import ChromaAlreadyExists, ChromaNotFound
from backend.new_core.edges import Edges
from backend.new_core.edges_repository import EdgesNotFound, EdgesTripleExists
from backend.new_core.format import Format
from backend.new_core.format_repository import FormatNotFound, FormatTripleExists
from backend.new_core.order.order import OrderID
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceNotFound,
)
from backend.new_core.values.percent import Percent
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import SqlLaminatorRepository
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.order.repository import SqlOrderRepository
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
from backend.storage.reference.repository import SqlReferenceRepository
from backend.test.new_core.in_memory_repositories import (
    InMemoryChromaRepository,
    InMemoryEdgesRepository,
    InMemoryFormatRepository,
    InMemoryOrderRepository,
    InMemoryReferenceRepository,
)
from backend.test.new_core.test_print_run import _RunPricingFixtures, build_worked_run
from backend.test.repository_contracts.entity_cases import BackendKind
from backend.test.repository_contracts.session_commit import CommitAfterMutation
from backend.test.storage.helpers import content_from_run, make_order

ValueT = TypeVar("ValueT")

__all__ = [
    "VALUE_CASES",
    "ValueCase",
    "reference_samples",
    "seed_order_for_reference",
]

# Copied from backend/test/storage/catalog_insert.py defaults (no catalog_insert import).
_SEED_EDGES = Edges(name="", bleeds=0, spacing=0)
_SEED_CHROMA = Chroma(
    name="4+0",
    cyan=Percent(100),
    magenta=Percent(100),
    yellow=Percent(100),
    black=Percent(100),
)

_REFERENCE_ORDER_ID = 1


@dataclass(frozen=True, slots=True)
class ValueCase[ValueT]:
    """Samples and factories for one value catalog contract."""

    id: str
    duplicate_error: type[BaseException]
    not_found_error: type[BaseException]
    first: ValueT
    second: ValueT
    _in_memory_factory: Callable[[], object]
    _sql_factory: Callable[[Session], object]

    def open(
        self,
        kind: BackendKind,
        request: pytest.FixtureRequest,
    ) -> object:
        """Returns an empty in-memory repo or a commit-wrapped SQL repo.

        :param kind: ``in_memory`` or ``sql``.
        :param request: pytest request for lazy ``db_session``.

        :return: repository implementing the value protocol.
        """
        if kind == "in_memory":
            return self._in_memory_factory()
        session: Session = request.getfixturevalue("db_session")
        inner = self._sql_factory(session)
        return CommitAfterMutation(inner, session)


def reference_samples(order_id: OrderID) -> tuple[Reference, Reference]:
    """Builds the two reference rows used in contract tests.

    :param order_id: persisted order the references point at.

    :return: first and second reference values.
    """
    first = Reference(name="first", description="a", order_id=order_id)
    second = Reference(name="second", description="b", order_id=order_id)
    return first, second


def reference_absent() -> Reference:
    """Reference value that was never stored (for delete-not-found).

    :return: a reference triple with no matching row.
    """
    return Reference(name="gone", description="y", order_id=OrderID(1))


def _persist_ctx_catalogs(session: Session, ctx: _RunPricingFixtures) -> None:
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
    wrap(SqlEdgesRepository).new(_SEED_EDGES)
    wrap(SqlChromaRepository).new(_SEED_CHROMA)


def seed_order_for_reference(
    kind: BackendKind,
    request: pytest.FixtureRequest,
) -> OrderID:
    """Persists one worked-run order and returns its id for reference tests.

    :param kind: ``in_memory`` or ``sql``.
    :param request: pytest request for lazy ``db_session``.

    :return: id of the stored order.
    """
    run, _, _, _, ctx = build_worked_run()
    order = make_order(_REFERENCE_ORDER_ID, content_from_run(run, count=1))
    if kind == "in_memory":
        InMemoryOrderRepository().save(order)
        return order.id
    session: Session = request.getfixturevalue("db_session")
    _persist_ctx_catalogs(session, ctx)
    CommitAfterMutation(SqlOrderRepository(session), session).save(order)
    return order.id


def _format_case() -> ValueCase[Format]:
    return ValueCase(
        id="format",
        duplicate_error=FormatTripleExists,
        not_found_error=FormatNotFound,
        first=Format("A", 210, 297),
        second=Format("B", 450, 320),
        _in_memory_factory=InMemoryFormatRepository,
        _sql_factory=SqlFormatRepository,
    )


def _edges_case() -> ValueCase[Edges]:
    return ValueCase(
        id="edges",
        duplicate_error=EdgesTripleExists,
        not_found_error=EdgesNotFound,
        first=Edges("std", 2, 5),
        second=Edges("wide", 3, 11),
        _in_memory_factory=InMemoryEdgesRepository,
        _sql_factory=SqlEdgesRepository,
    )


def _chroma_case() -> ValueCase[Chroma]:
    return ValueCase(
        id="chroma",
        duplicate_error=ChromaAlreadyExists,
        not_found_error=ChromaNotFound,
        first=Chroma(
            name="4+0",
            cyan=Percent(100),
            magenta=Percent(100),
            yellow=Percent(100),
            black=Percent(100),
        ),
        second=Chroma(
            name="4+4",
            cyan=Percent(200),
            magenta=Percent(200),
            yellow=Percent(200),
            black=Percent(200),
        ),
        _in_memory_factory=InMemoryChromaRepository,
        _sql_factory=SqlChromaRepository,
    )


def _reference_case() -> ValueCase[Reference]:
    placeholder = Reference(name="", description="", order_id=OrderID(0))
    return ValueCase(
        id="reference",
        duplicate_error=ReferenceAlreadyExists,
        not_found_error=ReferenceNotFound,
        first=placeholder,
        second=placeholder,
        _in_memory_factory=InMemoryReferenceRepository,
        _sql_factory=SqlReferenceRepository,
    )


VALUE_CASES: tuple[ValueCase[Any], ...] = (
    _format_case(),
    _edges_case(),
    _chroma_case(),
    _reference_case(),
)