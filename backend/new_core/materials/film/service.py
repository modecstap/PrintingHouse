"""Film entity catalog use cases."""

from __future__ import annotations

from backend.new_core.materials.film.factory import FilmFactory
from backend.new_core.materials.film.film import Film, FilmID
from backend.new_core.materials.film.repository import FilmRepository
from backend.new_core.values.money import Money


__all__ = ["FilmCatalog"]


class FilmCatalog:
    """Loads and edits films."""

    def __init__(
        self,
        films: FilmRepository,
        film_factory: FilmFactory,
    ) -> None:
        """Remembers the film store.

        :param films: the films.
        :param film_factory: the film factory.
        """
        self._films = films
        self._film_factory = film_factory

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

    def create_film(self, name: str, price: Money, density: int) -> FilmID:
        """Inserts a new film under an id from the factory.

        :param name: the name.
        :param price: the price.
        :param density: the density.

        :return: the FilmID result.
        """
        film = self._film_factory.create(name, price, density)
        self._films.save(film)
        return film.id

    def replace_film(self, film: Film) -> None:
        """Overwrites non-id fields of an existing film.

        :param film:

        :raises FilmNotFound: if there is no film with this id.
        """
        self._films.replace(film)

    def delete_film(self, film_id: FilmID) -> None:
        """Removes a film.

        :param film_id:

        :raises FilmNotFound: if there is no film.
        """
        self._films.delete(film_id)

    def film_densities(self) -> tuple[int, ...]:
        """Returns unique film densities from stored films.

        :return: the tuple[int, ...] result.
        """
        return self._films.distinct_film_densities()