"""Parametrized EntityRepository protocol contracts for entity catalogs."""

from __future__ import annotations

from typing import Any

import pytest

from backend.test.repository_contracts.entity_cases import (
    ENTITY_CASES,
    BackendKind,
    EntityCase,
)

_BACKENDS: tuple[BackendKind, ...] = ("in_memory", "sql")

_REPO_PARAMS = [
    pytest.param((case, kind), id=f"{case.id}-{kind}")
    for case in ENTITY_CASES
    for kind in _BACKENDS
]


@pytest.fixture(params=_REPO_PARAMS)
def entity_repo(
    request: pytest.FixtureRequest,
) -> tuple[EntityCase[Any, Any], Any]:
    """Opens an empty catalog repository for one entity kind and backend.

    :param request: pytest request carrying the parametrized case and backend.

    :return: frozen case samples and a fresh repository instance.
    """
    case, kind = request.param
    repo = case.open(kind, request)
    return case, repo


def test_next_id_on_empty_store_starts_at_zero_and_advances(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``next_id`` on an empty store returns ``Id(0)`` then ``Id(1)`` without saves.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    assert repo.next_id() == case.id_type(0)
    assert repo.next_id() == case.id_type(1)


def test_save_then_take_returns_same_entity(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``save`` then ``take`` returns the stored entity by id.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    repo.save(case.first)
    assert case.snapshot(repo.take(case.first.id)) == case.snapshot(case.first)


def test_duplicate_save_raises_occupied_error(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """A second ``save`` of the same id raises the catalog occupied error.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    repo.save(case.first)
    with pytest.raises(case.occupied_error):
        repo.save(case.first)


def test_take_missing_id_raises_not_found(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``take`` of a missing id raises the catalog not-found error.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    with pytest.raises(case.not_found_error):
        repo.take(case.missing_id)


def test_delete_missing_id_raises_not_found(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``delete`` of a missing id raises the catalog not-found error.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    with pytest.raises(case.not_found_error):
        repo.delete(case.missing_id)


def test_replace_missing_entity_raises_not_found(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``replace`` when the id is absent raises the catalog not-found error.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    with pytest.raises(case.not_found_error):
        repo.replace(case.missing_entity)


def test_replace_updates_stored_entity(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``replace`` after ``save`` overwrites fields for the same id.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    repo.save(case.first)
    repo.replace(case.updated_first)
    assert case.snapshot(repo.take(case.first.id)) == case.snapshot(case.updated_first)


def test_take_all_returns_entities_in_ascending_id_order(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """``take_all`` lists saved entities sorted by ascending id, not save order.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    repo.save(case.first)
    repo.save(case.second)
    loaded = repo.take_all()
    assert tuple(case.snapshot(entity) for entity in loaded) == (
        case.snapshot(case.second),
        case.snapshot(case.first),
    )


def test_delete_removes_entity_and_allows_id_reuse_on_save(
    entity_repo: tuple[EntityCase[Any, Any], Any],
) -> None:
    """After ``delete``, ``take`` misses the id, ``take_all`` shrinks, ``save`` reuses the id.

    :param entity_repo: the case and repository under test.
    """
    case, repo = entity_repo
    repo.save(case.first)
    repo.save(case.second)
    repo.delete(case.first.id)
    with pytest.raises(case.not_found_error):
        repo.take(case.first.id)
    assert tuple(case.snapshot(entity) for entity in repo.take_all()) == (
        case.snapshot(case.second),
    )
    repo.save(case.first)
    assert case.snapshot(repo.take(case.first.id)) == case.snapshot(case.first)