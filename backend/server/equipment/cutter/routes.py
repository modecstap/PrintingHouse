"""Cutter catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.cutter import CutterCatalog, CutterID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_cutter_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.cutter.dto import CutterDto, CutterWriteDto
from backend.server.equipment.cutter.mapping import (
    cutter_from_write_dto,
    cutter_to_dto,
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


@router.get("/cutters", response_model=list[CutterDto])
def list_cutters(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[CutterCatalog, Depends(get_cutter_catalog)],
) -> list[CutterDto]:
    """Returns every stored cutter.

    :param service: the service.

    :return: the list[CutterDto] result.
    """
    return [cutter_to_dto(row) for row in service.cutters()]


@router.get("/cutters/{cutter_id}", response_model=CutterDto)
def get_cutter(
    cutter_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[CutterCatalog, Depends(get_cutter_catalog)],
) -> CutterDto:
    """Returns one cutter by id.

    :param cutter_id: id of the cutter.
    :param service: the service.

    :return: the CutterDto result.
    """
    return cutter_to_dto(service.cutter(CutterID(cutter_id)))


@router.post("/cutters", response_model=CreatedIdDto)
def create_cutter(
    body: CutterWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[CutterCatalog, Depends(get_cutter_catalog)],
) -> CreatedIdDto:
    """Inserts a new cutter and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, max_stack = cutter_from_write_dto(body)
    new_id = service.create_cutter(name, max_stack)
    return CreatedIdDto(id=new_id.value)


@router.put("/cutters/{cutter_id}", status_code=204, response_class=Response)
def replace_cutter(
    cutter_id: int,
    body: CutterDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[CutterCatalog, Depends(get_cutter_catalog)],

) -> Response:
    """Replaces non-id fields of an existing cutter.

    :param cutter_id: id of the cutter.
    :param body: request body payload.
    :return: the Response result.
    """
    _require_body_id_matches_path(cutter_id, body.id)
    name, max_stack = cutter_from_write_dto(body)
    service.replace_cutter(CutterID(cutter_id), name, max_stack)
    return Response(status_code=204)


@router.delete("/cutters/{cutter_id}", status_code=204, response_class=Response)
def delete_cutter(
    cutter_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[CutterCatalog, Depends(get_cutter_catalog)],
) -> Response:
    """Removes a cutter.

    :param cutter_id: id of the cutter.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_cutter(CutterID(cutter_id))
    return Response(status_code=204)