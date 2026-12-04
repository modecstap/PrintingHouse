"""Builds spring catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring.repository import SpringRepository
from backend.new_core.materials.spring.spring import (
    BobbinSpring,
    SpringKind,
    StripSpring,
)
from backend.new_core.values.money import Money


__all__ = ["SpringFactory"]


class SpringFactory:
    """Allocates spring ids and builds springs."""

    def __init__(self, springs: SpringRepository) -> None:
        """Initializes this instance.

        :param springs: the springs.
        """
        self._springs = springs

    def create(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> BobbinSpring | StripSpring:
        """Builds a spring with a generated id.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.
        :param diameter: spring diameter in mm.

        :raises InvalidInput: when fields disagree with ``kind``.

        :return: ``BobbinSpring`` or ``StripSpring``.
        """
        spring_id = self._springs.next_id()
        if kind is SpringKind.BOBBIN:
            if length is not None:
                raise InvalidInput(
                    subject="BobbinSpring",
                    reason="у бабины не должно быть длины",
                )
            return BobbinSpring(spring_id, name, price, diameter)
        if length is None:
            raise InvalidInput(
                subject="StripSpring",
                reason="у полоски должна быть длина",
            )
        return StripSpring(spring_id, name, price, length, diameter)