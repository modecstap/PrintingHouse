"""Glue binder catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.glue_binder import GlueBinderCatalog, GlueBinderID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_glue_binder_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.glue_binder.dto import GlueBinderDto, GlueBinderWriteDto
from backend.server.equipment.glue_binder.dto import GlueBinderWriteDto
from backend.server.equipment.glue_binder.mapping import (
    glue_binder_from_write_dto,
    glue_binder_to_dto,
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


@router.get("/glue-binders", response_model=list[GlueBinderDto])
def list_glue_binders(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],
) -> list[GlueBinderDto]:
    return [glue_binder_to_dto(row) for row in service.glue_binders()]


@router.get("/glue-binders/{binder_id}", response_model=GlueBinderDto)
def get_glue_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],
) -> GlueBinderDto:
    return glue_binder_to_dto(service.glue_binder(GlueBinderID(binder_id)))


@router.post("/glue-binders", response_model=CreatedIdDto)
def create_glue_binder(
    body: GlueBinderWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],
) -> CreatedIdDto:
    name, startup = glue_binder_from_write_dto(body)
    new_id = service.create_glue_binder(name, startup)
    return CreatedIdDto(id=new_id.value)


@router.put("/glue-binders/{binder_id}", status_code=204, response_class=Response)
def replace_glue_binder(
    binder_id: int,
    body: GlueBinderDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],

) -> Response:
    _require_body_id_matches_path(binder_id, body.id)
    name, startup = glue_binder_from_write_dto(
        GlueBinderWriteDto(name=body.name, startup=body.startup),
    )
    service.replace_glue_binder(GlueBinderID(binder_id), name, startup)
    return Response(status_code=204)


@router.delete("/glue-binders/{binder_id}", status_code=204, response_class=Response)
def delete_glue_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],
) -> Response:
    service.delete_glue_binder(GlueBinderID(binder_id))
    return Response(status_code=204)