"""Frozen value samples and repo factories for ValueRepository contracts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TypeVar

import pytest
from sqlalchemy.orm import Session

from backend.new_core.chroma import Chroma, ChromaAlreadyExists, ChromaNotFound
from backend.new_core.coating import Coating, CoatingAlreadyExists, CoatingNotFound
from backend.new_core.edges import Edges, EdgesNotFound, EdgesTripleExists
from backend.new_core.format import Format, FormatNotFound, FormatTripleExists
from backend.new_core.order.order import OrderID
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import ReferenceAlreadyExists, ReferenceNotFound
from backend.new_core.values.percent import Percent
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.coating.coating_repository import SqlCoatingRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.reference.repository import SqlReferenceRepository
from backend.test.new_core.in_memory_repositories import (
    InMemoryChromaRepository,
    InMemoryCoatingRepository,
    InMemoryEdgesRepository,
    InMemoryFormatRepository,
    InMemoryOrderRepository,
    InMemoryReferenceRepository,
)
from backend.test.repository_contracts.entity_cases import BackendKind
from backend.test.repository_contracts.order_seed import build_contract_order, persist_ctx_catalogs
from backend.test.repository_contracts.session_commit import CommitAfterMutation

ValueT = TypeVar("ValueT")

__all__ = ["VALUE_CASES", "ValueCase", "reference_samples", "seed_order_for_reference"]

_REF_ORDER = 1
_FILL100 = (Percent(100),) * 4
_FILL200 = (Percent(200),) * 4


@dataclass(frozen=True, slots=True)
class ValueCase[ValueT]:
    id: str
    duplicate_error: type[BaseException]
    not_found_error: type[BaseException]
    first: ValueT
    second: ValueT
    _in_memory_factory: Callable[[], object]
    _sql_factory: Callable[[Session], object]

    def open(self, kind: BackendKind, request: pytest.FixtureRequest) -> object:
        if kind == "in_memory":
            return self._in_memory_factory()
        session: Session = request.getfixturevalue("db_session")
        return CommitAfterMutation(self._sql_factory(session), session)


def reference_samples(order_id: OrderID) -> tuple[Reference, Reference]:
    return Reference("first", "a", order_id), Reference("second", "b", order_id)


def reference_absent() -> Reference:
    return Reference("gone", "y", OrderID(1))


def seed_order_for_reference(kind: BackendKind, request: pytest.FixtureRequest) -> OrderID:
    order, ctx = build_contract_order(_REF_ORDER)
    if kind == "in_memory":
        InMemoryOrderRepository().save(order)
        return order.id
    session: Session = request.getfixturevalue("db_session")
    persist_ctx_catalogs(session, ctx)
    CommitAfterMutation(SqlOrderRepository(session), session).save(order)
    return order.id


def _chroma(name: str, fills: tuple[Percent, Percent, Percent, Percent]) -> Chroma:
    return Chroma(name=name, cyan=fills[0], magenta=fills[1], yellow=fills[2], black=fills[3])


VALUE_CASES: tuple[ValueCase[Any], ...] = (
    ValueCase("format", FormatTripleExists, FormatNotFound, Format("A", 210, 297), Format("B", 450, 320), InMemoryFormatRepository, SqlFormatRepository),
    ValueCase("edges", EdgesTripleExists, EdgesNotFound, Edges("std", 2, 5), Edges("wide", 3, 11), InMemoryEdgesRepository, SqlEdgesRepository),
    ValueCase("chroma", ChromaAlreadyExists, ChromaNotFound, _chroma("4+0", _FILL100), _chroma("4+4", _FILL200), InMemoryChromaRepository, SqlChromaRepository),
    ValueCase(
        "coating",
        CoatingAlreadyExists,
        CoatingNotFound,
        Coating("Матовая"),
        Coating("Глянцевая"),
        InMemoryCoatingRepository,
        SqlCoatingRepository,
    ),
    ValueCase(
        "reference",
        ReferenceAlreadyExists,
        ReferenceNotFound,
        Reference("", "", OrderID(0)),
        Reference("", "", OrderID(0)),
        InMemoryReferenceRepository,
        SqlReferenceRepository,
    ),
)