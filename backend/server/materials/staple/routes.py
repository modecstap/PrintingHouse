"""Staple catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from backend.new_core.materials.staple import StapleCatalog, StapleID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_staple_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.materials.staple.dto import StapleReadDto, StapleWriteDto
from backend.server.materials.staple.mapping import (
    staple_from_write_dto,
    staple_to_read_dto,
)

router = APIRouter()


@router.get("/staples", response_model=list[StapleReadDto])
def list_staples(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> list[StapleReadDto]:
    return [staple_to_read_dto(row) for row in service.staples()]


@router.get("/staples/{staple_id}", response_model=StapleReadDto)
def get_staple(
    staple_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> StapleReadDto:
    return staple_to_read_dto(service.staple(StapleID(staple_id)))


@router.post("/staples", response_model=CreatedIdDto)
def create_staple(
    body: StapleWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> CreatedIdDto:
    name, price = staple_from_write_dto(body)
    new_id = service.create_staple(name, price)
    return CreatedIdDto(id=new_id.value)


@router.put("/staples/{staple_id}", status_code=204, response_class=Response)
def replace_staple(
    staple_id: int,
    body: StapleWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],

) -> Response:
    name, price = staple_from_write_dto(body)
    service.replace_staple(StapleID(staple_id), name, price)
    return Response(status_code=204)


@router.delete("/staples/{staple_id}", status_code=204, response_class=Response)
def delete_staple(
    staple_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> Response:
    service.delete_staple(StapleID(staple_id))
    return Response(status_code=204)