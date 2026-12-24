"""Builds spring catalog rows with ids from the store."""

from __future__ import annotations

from backend.new_core.errors import InvalidInput
from backend.new_core.materials.spring.repository import SpringRepository
from backend.new_core.materials.spring.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
    _canonical_spring_name,
    _require_positive_diameter,
    _require_positive_strip_length,
)
from backend.new_core.values import Money


__all__ = ["SpringFactory"]


class SpringFactory:
    """Allocates spring ids and builds springs."""

    def __init__(self, springs: SpringRepository) -> None:
        """Initializes this instance.

        :param springs: the springs.
        """
        self._springs = springs

    def new(
        self,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> BobbinSpring | StripSpring:
        """Builds a spring with a generated id and validated birth fields.

        :param name: the name.
        :param price: the price.
        :param kind: bobbin or strip.
        :param length: strip length in mm; must be ``None`` for bobbin.
        :param diameter: spring diameter in mm.

        :raises InvalidInput: when fields disagree with ``kind`` or name is blank.

        :return: ``BobbinSpring`` or ``StripSpring``.
        """
        spring_id = self._springs.next_id()
        if kind is SpringKind.BOBBIN:
            if length is not None:
                raise InvalidInput(
                    subject="BobbinSpring",
                    reason="у бабины не должно быть длины",
                )
            canonical = _canonical_spring_name(name, "BobbinSpring")
            _require_positive_diameter(diameter, "BobbinSpring")
            return BobbinSpring(spring_id, canonical, price, diameter)
        if length is None:
            raise InvalidInput(
                subject="StripSpring",
                reason="у полоски должна быть длина",
            )
        canonical = _canonical_spring_name(name, "StripSpring")
        _require_positive_strip_length(length)
        _require_positive_diameter(diameter, "StripSpring")
        return StripSpring(spring_id, canonical, price, length, diameter)

    @classmethod
    def rehydrate(
        cls,
        id: SpringID,
        name: str,
        price: Money,
        kind: SpringKind,
        length: int | None,
        diameter: int,
    ) -> Spring:  # pylint: disable=redefined-builtin
        """Rebuilds spring from persisted fields without allocating an id.

        :param id: stored spring id.
        :param name: stored name.
        :param price: stored price.
        :param kind: bobbin or strip.
        :param length: strip length; ``None`` for bobbin or missing strip data.
        :param diameter: stored diameter.

        :return: spring, marked corrupt when stored shape violates birth invariants.
        """
        if kind is SpringKind.BOBBIN:
            spring = BobbinSpring(id, name, price, diameter)
            if (
                not name.strip()
                or diameter <= 0
                or length is not None
            ):
                spring.mark_corrupt()
            return spring
        strip_length = length if length is not None else 0
        spring = StripSpring(id, name, price, strip_length, diameter)
        if (
            not name.strip()
            or length is None
            or length <= 0
            or diameter <= 0
        ):
            spring.mark_corrupt()
        return spring