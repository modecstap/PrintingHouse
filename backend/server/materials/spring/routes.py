"""Spring catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from backend.new_core.materials.spring import SpringCatalog, SpringID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_spring_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.materials.spring.dto import SpringDto, SpringReadDto
from backend.server.materials.spring.mapping import (
    spring_from_write_dto,
    spring_to_read_dto,
)

router = APIRouter()


@router.get("/springs", response_model=list[SpringReadDto])
def list_springs(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> list[SpringReadDto]:
    """Returns every stored spring.

    :param service: the service.

    :return: the list[SpringReadDto] result.
    """
    return [spring_to_read_dto(row) for row in service.springs()]


@router.get("/springs/{spring_id}", response_model=SpringReadDto)
def get_spring(
    spring_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> SpringReadDto:
    """Returns one spring by id.

    :param spring_id: id of the spring.
    :param service: the service.

    :return: the SpringReadDto result.
    """
    return spring_to_read_dto(service.spring(SpringID(spring_id)))


@router.post("/springs", response_model=CreatedIdDto)
def create_spring(
    body: SpringDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> CreatedIdDto:
    """Inserts a new spring and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, price, kind, length, diameter = spring_from_write_dto(body)
    new_id = service.create_spring(name, price, kind, length, diameter)
    return CreatedIdDto(id=new_id.value)


@router.put("/springs/{spring_id}", status_code=204, response_class=Response)
def replace_spring(
    spring_id: int,
    body: SpringDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],

) -> Response:
    """Replaces non-id fields of an existing spring.

    :param spring_id: id of the spring.
    :param body: request body payload.
    :return: the Response result.
    """
    name, price, kind, length, diameter = spring_from_write_dto(body)
    service.replace_spring(
        SpringID(spring_id),
        name,
        price,
        kind,
        length,
        diameter,
    )
    return Response(status_code=204)


@router.delete("/springs/{spring_id}", status_code=204, response_class=Response)
def delete_spring(
    spring_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> Response:
    """Removes a spring.

    :param spring_id: id of the spring.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_spring(SpringID(spring_id))
    return Response(status_code=204)