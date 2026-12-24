"""Laminator catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.laminator import LaminatorCatalog, LaminatorID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_laminator_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.laminator.dto import LaminatorDto, LaminatorWriteDto
from backend.server.equipment.laminator.mapping import (
    laminator_from_write_dto,
    laminator_to_dto,
)

router = APIRouter()


def _require_body_id_matches_path(path_id: int, body_id: int) -> None:
    """Handles require body id matches path.

    :param path_id: id of the path.
    :param body_id: id of the body.

    :raises HTTPException: when the operation fails.
    """
    if body_id != path_id:
        raise HTTPException(
            status_code=400,
            detail="id в теле запроса должен совпадать с id в пути",
        )


@router.get("/laminators", response_model=list[LaminatorDto])
def list_laminators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],
) -> list[LaminatorDto]:
    """Returns every stored laminator.

    :param service: the service.

    :return: the list[LaminatorDto] result.
    """
    return [laminator_to_dto(row) for row in service.laminators()]


@router.get("/laminators/{laminator_id}", response_model=LaminatorDto)
def get_laminator(
    laminator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],
) -> LaminatorDto:
    """Returns one laminator by id.

    :param laminator_id: id of the laminator.
    :param service: the service.

    :return: the LaminatorDto result.
    """
    return laminator_to_dto(service.laminator(LaminatorID(laminator_id)))


@router.post("/laminators", response_model=CreatedIdDto)
def create_laminator(
    body: LaminatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],
) -> CreatedIdDto:
    """Inserts a new laminator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, startup, kind = laminator_from_write_dto(body)
    new_id = service.create_laminator(name, startup, kind)
    return CreatedIdDto(id=new_id.value)


@router.put("/laminators/{laminator_id}",
            status_code=204, response_class=Response)
def replace_laminator(
    laminator_id: int,
    body: LaminatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],

) -> Response:
    """Replaces non-id fields of an existing laminator.

    :param laminator_id: id of the laminator.
    :param body: request body payload.
    :return: the Response result.
    """
    _require_body_id_matches_path(laminator_id, body.id)
    name, startup, kind = laminator_from_write_dto(body)
    service.replace_laminator(LaminatorID(laminator_id), name, startup, kind)
    return Response(status_code=204)


@router.delete("/laminators/{laminator_id}",
               status_code=204, response_class=Response)
def delete_laminator(
    laminator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],
) -> Response:
    """Removes a laminator.

    :param laminator_id: id of the laminator.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_laminator(LaminatorID(laminator_id))
    return Response(status_code=204)