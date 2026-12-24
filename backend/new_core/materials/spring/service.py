"""Spring entity catalog use cases."""

from __future__ import annotations

from backend.new_core.materials.spring.factory import SpringFactory
from backend.new_core.materials.spring.repository import SpringRepository
from backend.new_core.materials.spring.spring import Spring, SpringID, SpringKind
from backend.new_core.values import Money


__all__ = ["SpringCatalog"]


class SpringCatalog:
    """Loads and edits springs."""

    def __init__(
        self,
        springs: SpringRepository,
        spring_factory: SpringFactory,
    ) -> None:
        """Remembers the spring store.

        :param springs: the springs.
        :param spring_factory: the spring factory.
        """
        self._springs = springs
        self._spring_factory = spring_factory

    def springs(self) -> tuple[Spring, ...]:
        """Returns every stored spring.

        :return: the tuple[Spring, ...] result.
        """
        return self._springs.take_all()

    def spring(self, spring_id: SpringID) -> Spring:
        """Returns one spring.

        :param spring_id: id of the spring.

        :raises SpringNotFound: if there is no spring.

        :return: the Spring result.
        """
        return self._springs.take(spring_id)

    def create_spring(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> SpringID:
        """Inserts a new spring; the store assigns the id.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.
        :param diameter: spring diameter in mm.

        :raises InvalidInput: when fields disagree with ``kind`` or name is blank.

        :return: the SpringID result.
        """
        spring = self._spring_factory.new(name, price, kind, length, diameter)
        self._springs.save(spring)
        return spring.id

    def replace_spring(
        self,
        spring_id: SpringID,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> None:
        """Overwrites non-id fields of an existing spring after loading it.

        :param spring_id: id of the spring to update.
        :param name: new display name.
        :param price: new price.
        :param kind: bobbin or strip discriminator from the write payload.
        :param length: strip length when ``kind`` is strip.
        :param diameter: spring diameter in mm.

        :raises SpringNotFound: if there is no spring with this id.
        :raises InvalidInput: when fields disagree with ``kind`` or name is blank.
        """
        spring = self._springs.take(spring_id)
        spring.replace(name, price, kind, length, diameter)
        self._springs.replace(spring)

    def delete_spring(self, spring_id: SpringID) -> None:
        """Removes a spring.

        :param spring_id:

        :raises SpringNotFound: if there is no spring.
        :raises SpringInUse: if another row still references this spring.
        """
        self._springs.delete(spring_id)