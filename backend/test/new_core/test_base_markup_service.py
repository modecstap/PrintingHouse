"""Behavior of base markup singleton use cases."""

from dataclasses import dataclass, field

from backend.new_core.base_markup import (
    DEFAULT_BASE_MARKUPS,
    BaseMarkups,
    BaseMarkupService,
)
from backend.new_core.values.percent import Percent


__all__ = [
    "test_load_returns_default_when_empty",
    "test_load_returns_saved_triple",
    "test_save_then_load_persists_triple_including_zero_and_negative",
    "test_second_save_replaces_stored_triple",
    "test_load_on_empty_repo_does_not_call_save",
]


@dataclass
class InMemoryBaseMarkupRepository:
    """In-memory singleton store for tests."""

    stored: BaseMarkups | None = None
    save_called: bool = field(default=False, init=False)

    def load(self) -> BaseMarkups | None:
        """Returns the stored triple.

        :return: the ``BaseMarkups`` or ``None``.
        """
        return self.stored

    def save(self, markups: BaseMarkups) -> None:
        """Upserts the singleton triple.

        :param markups: the values to store.
        """
        self.save_called = True
        self.stored = markups


def _service(
    repository: InMemoryBaseMarkupRepository | None = None,
) -> BaseMarkupService:
    """Builds a service wired to the in-memory repository.

    :param repository: optional store; a new empty one is used when omitted.

    :return: the ``BaseMarkupService`` instance.
    """
    return BaseMarkupService(repository or InMemoryBaseMarkupRepository())


def test_load_returns_default_when_empty():
    """When nothing is stored, load yields the built-in 80/80/80 default."""
    assert _service().load() == DEFAULT_BASE_MARKUPS


def test_load_returns_saved_triple():
    """Load returns a triple that was placed in the repository."""
    saved = BaseMarkups(Percent(10), Percent(20), Percent(30))
    repo = InMemoryBaseMarkupRepository(stored=saved)

    assert _service(repo).load() == saved


def test_save_then_load_persists_triple_including_zero_and_negative():
    """Save then load round-trips zero and negative integer markups."""
    service = _service()
    markups = BaseMarkups(Percent(0), Percent(-5), Percent(15))

    service.save(markups)

    assert service.load() == markups


def test_second_save_replaces_stored_triple():
    """A second save replaces the previous singleton values."""
    service = _service()
    first = BaseMarkups(Percent(1), Percent(2), Percent(3))
    second = BaseMarkups(Percent(40), Percent(50), Percent(60))

    service.save(first)
    service.save(second)

    assert service.load() == second


def test_load_on_empty_repo_does_not_call_save():
    """Loading from an empty store must not insert defaults via save."""
    repo = InMemoryBaseMarkupRepository()

    loaded = _service(repo).load()

    assert loaded == DEFAULT_BASE_MARKUPS
    assert repo.save_called is False