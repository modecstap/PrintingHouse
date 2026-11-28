"""Parametrized ValueRepository protocol contracts for value catalogs."""

from __future__ import annotations

from typing import Any

import pytest

from backend.test.repository_contracts.entity_cases import BackendKind
from backend.test.repository_contracts.value_cases import (
    VALUE_CASES,
    ValueCase,
    reference_absent,
    reference_samples,
    seed_order_for_reference,
)

_BACKENDS: tuple[BackendKind, ...] = ("in_memory", "sql")

_VALUE_PARAMS = [
    pytest.param((case, kind), id=f"{case.id}-{kind}")
    for case in VALUE_CASES
    for kind in _BACKENDS
]


@pytest.fixture(params=_VALUE_PARAMS)
def value_repo(
    request: pytest.FixtureRequest,
) -> tuple[ValueCase[Any], Any, BackendKind]:
    """Opens an empty value catalog for one kind and backend.

    :param request: pytest request carrying the parametrized case and backend.

    :return: frozen case samples, a fresh repository, and the backend kind.
    """
    case, kind = request.param
    repo = case.open(kind, request)
    return case, repo, kind


def _pair(
    case: ValueCase[Any],
    kind: BackendKind,
    request: pytest.FixtureRequest,
) -> tuple[Any, Any]:
    if case.id == "reference":
        order_id = seed_order_for_reference(kind, request)
        return reference_samples(order_id)
    return case.first, case.second


def test_all_on_empty_store_is_empty(
    value_repo: tuple[ValueCase[Any], Any, BackendKind],
) -> None:
    """``all`` on an empty catalog returns an empty tuple.

    :param value_repo: the case, repository, and backend under test.
    """
    _, repo, _ = value_repo
    assert repo.all() == ()


def test_new_two_values_then_all_returns_insertion_order(
    value_repo: tuple[ValueCase[Any], Any, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """Sequential ``new`` calls make ``all`` list values in store order.

    :param value_repo: the case, repository, and backend under test.
    :param request: pytest request for reference order seeding on SQL.
    """
    case, repo, kind = value_repo
    first, second = _pair(case, kind, request)
    repo.new(first)
    repo.new(second)
    assert repo.all() == (first, second)


def test_duplicate_new_raises_duplicate_error(
    value_repo: tuple[ValueCase[Any], Any, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """A second ``new`` of the same value raises the duplicate error.

    :param value_repo: the case, repository, and backend under test.
    :param request: pytest request for reference order seeding on SQL.
    """
    case, repo, kind = value_repo
    first, _ = _pair(case, kind, request)
    repo.new(first)
    with pytest.raises(case.duplicate_error):
        repo.new(first)


def test_delete_then_all_shrinks_and_second_delete_raises_not_found(
    value_repo: tuple[ValueCase[Any], Any, BackendKind],
    request: pytest.FixtureRequest,
) -> None:
    """``delete`` removes one row; deleting it again raises not-found.

    :param value_repo: the case, repository, and backend under test.
    :param request: pytest request for reference order seeding on SQL.
    """
    case, repo, kind = value_repo
    first, second = _pair(case, kind, request)
    repo.new(first)
    repo.new(second)
    repo.delete(first)
    assert repo.all() == (second,)
    with pytest.raises(case.not_found_error):
        repo.delete(first)


def test_delete_never_stored_raises_not_found(
    value_repo: tuple[ValueCase[Any], Any, BackendKind],
) -> None:
    """``delete`` of a value that was never stored raises not-found.

    :param value_repo: the case, repository, and backend under test.
    """
    case, repo, _ = value_repo
    absent = reference_absent() if case.id == "reference" else case.first
    with pytest.raises(case.not_found_error):
        repo.delete(absent)