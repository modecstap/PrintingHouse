"""Two persistence marker protocols in new_core.

``EntityRepository``: ``next_id``, then ``save`` under ``entity.id``, ``take``,
``delete`` by identity. Orders, equipment, staff, sheet, film, and spring.

``ValueRepository``: ``all``, ``new``, and ``delete`` by field equality. Format,
edges, chroma, and reference. The table primary key is not on the domain object.
"""

from __future__ import annotations

from typing import Protocol, TypeVar

EntityT = TypeVar("EntityT")
IdT = TypeVar("IdT")

__all__ = [
    "EntityRepository",
    "EntityT",
    "IdT",
]


class EntityRepository(Protocol[EntityT, IdT]):
    """Persistence for an entity: lookup and insert by identity."""

    def next_id(self) -> IdT: ...

    def save(self, entity: EntityT) -> None: ...

    def take(self, entity_id: IdT) -> EntityT: ...

    def delete(self, entity_id: IdT) -> None: ...