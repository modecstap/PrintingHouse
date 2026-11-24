"""Two persistence shapes in new_core.

Entity repositories keep objects whose identity is part of the domain:
the caller takes ``generate_id()``, then ``save(entity)``.

Value catalogs keep values: the store assigns a lookup id on
``add(fields)``. The same field tuple may be reused with ``find_or_add``.
That id is a handle for storage and references, not domain identity.
"""

from typing import Protocol


__all__ = [
    "EntityRepository",
    "ValueCatalog",
]


class EntityRepository(Protocol):
    """Persistence for an entity: lookup and insert by identity."""


class ValueCatalog(Protocol):
    """Persistence for a value: the store assigns a lookup id on add."""
