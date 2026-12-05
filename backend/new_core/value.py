"""Catalog values identified by field equality, not a table primary key."""

from typing import Protocol, TypeVar


__all__ = [
    "ValueObject",
    "ValueRepository",
]


class ValueObject:
    """Plain base type for format, edges, chroma, coating, and reference catalog values."""


T = TypeVar("T", bound=ValueObject)


class ValueRepository(Protocol[T]):
    """Persistence for values: list, insert, and delete by field equality."""

    def all(self) -> tuple[T, ...]:
        """Returns every stored value in table id order."""
        ...

    def new(self, value: T) -> None:
        """Stores a new value or rejects a duplicate."""
        ...

    def delete(self, value: T) -> None:
        """Removes this value or reports that it is missing."""
        ...