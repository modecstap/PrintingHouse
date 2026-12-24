"""Film entity catalog use cases."""

from __future__ import annotations

from backend.new_core.coating import Coating
from backend.new_core.coating.repository import CoatingRepository
from backend.new_core.errors import InvalidInput
from backend.new_core.materials.film.factory import FilmFactory
from backend.new_core.format import Format
from backend.new_core.materials.film.film import Film, FilmID, LaminateKind
from backend.new_core.materials.film.film_density import FilmDensity
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.values import Money


__all__ = ["FilmCatalog"]


class FilmCatalog:
    """Loads and edits films."""

    def __init__(
        self,
        films: FilmRepository,
        film_factory: FilmFactory,
        coatings: CoatingRepository,
    ) -> None:
        """Remembers the film store.

        :param films: the films.
        :param film_factory: the film factory.
        :param coatings: coating value catalog for existence checks.
        """
        self._films = films
        self._film_factory = film_factory
        self._coatings = coatings

    def films(self) -> tuple[Film, ...]:
        """Returns every stored film.

        :return: the tuple[Film, ...] result.
        """
        return self._films.take_all()

    def film(self, film_id: FilmID) -> Film:
        """Returns one film.

        :param film_id: id of the film.

        :raises FilmNotFound: if there is no film.

        :return: the Film result.
        """
        return self._films.take(film_id)

    def create_film(
        self,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> FilmID:
        """Inserts a new film under an id from the factory.

        :param name: the name.
        :param price: the price.
        :param density: the density value object.
        :param coating: catalog coating; must already exist.
        :param kind: roll or packet.
        :param format: packet size; required when ``kind`` is packet.

        :raises InvalidInput: if the coating is not in the catalog.

        :return: the FilmID result.
        """
        self._ensure_coating_stored(coating)
        film = self._film_factory.new(
            name,
            price,
            density,
            coating,
            kind,
            format,
        )
        self._films.save(film)
        return film.id

    def replace_film(
        self,
        film_id: FilmID,
        name: str,
        price: Money,
        density: FilmDensity,
        coating: Coating,
        kind: LaminateKind,
        format: Format | None = None,
    ) -> None:
        """Overwrites non-id fields of an existing film after loading it.

        :param film_id: id of the film to update.
        :param name: new display name.
        :param price: new price.
        :param density: new density.
        :param coating: catalog coating; must already exist.
        :param kind: roll or packet discriminator from the write payload.
        :param format: packet size when ``kind`` is packet.

        :raises FilmNotFound: if there is no film with this id.
        :raises InvalidInput: if the coating is not in the catalog or kind mismatches.
        """
        self._ensure_coating_stored(coating)
        film = self._films.take(film_id)
        film.replace(name, price, density, coating, kind, format)
        self._films.replace(film)

    def delete_film(self, film_id: FilmID) -> None:
        """Removes a film.

        :param film_id:

        :raises FilmNotFound: if there is no film.
        :raises FilmInUse: if another row still references this film.
        """
        self._films.delete(film_id)

    def film_densities(self) -> tuple[int, ...]:
        """Returns unique film densities from stored films.

        :return: the tuple[int, ...] result.
        """
        return self._films.distinct_film_densities()

    def _ensure_coating_stored(self, coating: Coating) -> None:
        """Rejects films whose coating name is not in the catalog.

        :param coating: the coating value.

        :raises InvalidInput: when the name is not stored.
        """
        if coating not in self._coatings.all():
            raise InvalidInput("Film", f"покрытия нет, name={coating.name}")