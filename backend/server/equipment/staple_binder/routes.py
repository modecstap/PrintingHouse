"""Staple binder catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.staple_binder import (
    StapleBinderCatalog,
    StapleBinderID,
)
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_staple_binder_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.staple_binder.dto import (
    StapleBinderDto,
    StapleBinderWriteDto,
)
from backend.server.equipment.staple_binder.mapping import (
    staple_binder_from_write_dto,
    staple_binder_to_dto,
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


@router.get("/staple-binders", response_model=list[StapleBinderDto])
def list_staple_binders(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],
) -> list[StapleBinderDto]:
    return [staple_binder_to_dto(row) for row in service.staple_binders()]


@router.get("/staple-binders/{binder_id}", response_model=StapleBinderDto)
def get_staple_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],
) -> StapleBinderDto:
    return staple_binder_to_dto(service.staple_binder(StapleBinderID(binder_id)))


@router.post("/staple-binders", response_model=CreatedIdDto)
def create_staple_binder(
    body: StapleBinderWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],
) -> CreatedIdDto:
    name, startup = staple_binder_from_write_dto(body)
    new_id = service.create_staple_binder(name, startup)
    return CreatedIdDto(id=new_id.value)


@router.put("/staple-binders/{binder_id}", status_code=204, response_class=Response)
def replace_staple_binder(
    binder_id: int,
    body: StapleBinderDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],

) -> Response:
    _require_body_id_matches_path(binder_id, body.id)
    name, startup = staple_binder_from_write_dto(
        StapleBinderWriteDto(name=body.name, startup=body.startup),
    )
    service.replace_staple_binder(StapleBinderID(binder_id), name, startup)
    return Response(status_code=204)


@router.delete("/staple-binders/{binder_id}", status_code=204, response_class=Response)
def delete_staple_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],
) -> Response:
    service.delete_staple_binder(StapleBinderID(binder_id))
    return Response(status_code=204)