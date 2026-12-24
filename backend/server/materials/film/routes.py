"""Film catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from backend.new_core.materials.film import FilmCatalog, FilmID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_film_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.materials.film.dto import FilmDto, FilmReadDto
from backend.server.materials.film.mapping import film_from_write_dto, film_to_read_dto

router = APIRouter()


@router.get("/films", response_model=list[FilmReadDto])
def list_films(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> list[FilmReadDto]:
    """Returns every stored film.

    :param service: the service.

    :return: the list[FilmReadDto] result.
    """
    return [film_to_read_dto(row) for row in service.films()]


@router.get("/films/{film_id}", response_model=FilmReadDto)
def get_film(
    film_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> FilmReadDto:
    """Returns one film by id.

    :param film_id: id of the film.
    :param service: the service.

    :return: the FilmReadDto result.
    """
    return film_to_read_dto(service.film(FilmID(film_id)))


@router.post("/films", response_model=CreatedIdDto)
def create_film(
    body: FilmDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> CreatedIdDto:
    """Inserts a new film and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, price, density, coating, kind, packet_format = film_from_write_dto(body)
    new_id = service.create_film(
        name,
        price,
        density,
        coating,
        kind,
        packet_format,
    )
    return CreatedIdDto(id=new_id.value)


@router.put("/films/{film_id}", status_code=204, response_class=Response)
def replace_film(
    film_id: int,
    body: FilmDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],

) -> Response:
    """Replaces non-id fields of an existing film.

    :param film_id: id of the film.
    :param body: request body payload.
    :return: the Response result.
    """
    name, price, density, coating, kind, packet_format = film_from_write_dto(body)
    service.replace_film(
        FilmID(film_id),
        name,
        price,
        density,
        coating,
        kind,
        packet_format,
    )
    return Response(status_code=204)


@router.delete("/films/{film_id}", status_code=204, response_class=Response)
def delete_film(
    film_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> Response:
    """Removes a film.

    :param film_id: id of the film.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_film(FilmID(film_id))
    return Response(status_code=204)


@router.get("/film-densities", response_model=list[int])
def list_film_densities(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> list[int]:
    """Returns unique film densities across stored films.

    :param service: the service.

    :return: the list[int] result.
    """
    return list(service.film_densities())