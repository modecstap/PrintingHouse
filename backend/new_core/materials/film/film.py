"""A film name, its price, and its density."""

from dataclasses import dataclass

from backend.new_core.coating.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.values.money import Money


__all__ = [
    "FilmID",
    "Film",
]

@dataclass(frozen=True, slots=True)
class FilmID:
    """Value Object. Identity of a film entity."""

    value: int

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the operation fails.
        """
        if self.value < 0:
            raise InvalidInput(
                "film id",
                f"id меньше 0, id={self.value}",
            )


@dataclass(frozen=True, slots=True)
class Film:
    """Entity. Name, price, density, and catalog coating.

    Density and coating do not change the money of a run.
    """

    id: FilmID
    name: str
    price: Money
    density: FilmDensity
    coating: Coating
