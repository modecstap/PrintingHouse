"""Glue catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from backend.new_core.materials.glue import GlueCatalog, GlueID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_glue_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.materials.glue.dto import GlueReadDto, GlueWriteDto
from backend.server.materials.glue.mapping import (
    glue_from_write_dto,
    glue_to_read_dto,
)

router = APIRouter()


@router.get("/glues", response_model=list[GlueReadDto])
def list_glues(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> list[GlueReadDto]:
    return [glue_to_read_dto(row) for row in service.glues()]


@router.get("/glues/{glue_id}", response_model=GlueReadDto)
def get_glue(
    glue_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> GlueReadDto:
    return glue_to_read_dto(service.glue(GlueID(glue_id)))


@router.post("/glues", response_model=CreatedIdDto)
def create_glue(
    body: GlueWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> CreatedIdDto:
    name, price = glue_from_write_dto(body)
    new_id = service.create_glue(name, price)
    return CreatedIdDto(id=new_id.value)


@router.put("/glues/{glue_id}", status_code=204, response_class=Response)
def replace_glue(
    glue_id: int,
    body: GlueWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],

) -> Response:
    name, price = glue_from_write_dto(body)
    service.replace_glue(GlueID(glue_id), name, price)
    return Response(status_code=204)


@router.delete("/glues/{glue_id}", status_code=204, response_class=Response)
def delete_glue(
    glue_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> Response:
    service.delete_glue(GlueID(glue_id))
    return Response(status_code=204)