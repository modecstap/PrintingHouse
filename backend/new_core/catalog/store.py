"""Three persistence shapes in new_core.

``EntityRepository``: the caller takes ``generate_id()``, then ``save``.
Printers, other equipment, staff, and orders. The id is domain identity.

``ValueCatalog``: the store assigns the id on ``add``. Sheet, Film, and Spring.
That id is the entity's identity. They are not switched to ``generate_id`` +
``save``.

``ValueRepository``: ``all``, ``new``, and ``delete`` by field equality. Format,
Edges, and Chroma. The table primary key is not on the domain object.
"""

from typing import Protocol


__all__ = [
    "EntityRepository",
    "ValueCatalog",
]


class EntityRepository(Protocol):
    """Persistence for an entity: lookup and insert by identity."""


class ValueCatalog(Protocol):
    """Persistence for sheet, film, and spring: the store assigns the id on add.

    For those three catalogs that id is entity identity.
    """