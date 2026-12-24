"""Spiral binder catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.spiral_binder import (
    SpiralBinderCatalog,
    SpiralBinderID,
)
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_spiral_binder_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.spiral_binder.dto import (
    SpiralBinderDto,
    SpiralBinderWriteDto,
)
from backend.server.equipment.spiral_binder.mapping import (
    spiral_binder_from_write_dto,
    spiral_binder_to_dto,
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


@router.get("/spiral-binders", response_model=list[SpiralBinderDto])
def list_spiral_binders(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],
) -> list[SpiralBinderDto]:
    return [spiral_binder_to_dto(row) for row in service.spiral_binders()]


@router.get("/spiral-binders/{binder_id}", response_model=SpiralBinderDto)
def get_spiral_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],
) -> SpiralBinderDto:
    return spiral_binder_to_dto(service.spiral_binder(SpiralBinderID(binder_id)))


@router.post("/spiral-binders", response_model=CreatedIdDto)
def create_spiral_binder(
    body: SpiralBinderWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],
) -> CreatedIdDto:
    name, startup = spiral_binder_from_write_dto(body)
    new_id = service.create_spiral_binder(name, startup)
    return CreatedIdDto(id=new_id.value)


@router.put("/spiral-binders/{binder_id}", status_code=204, response_class=Response)
def replace_spiral_binder(
    binder_id: int,
    body: SpiralBinderDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],

) -> Response:
    _require_body_id_matches_path(binder_id, body.id)
    name, startup = spiral_binder_from_write_dto(
        SpiralBinderWriteDto(name=body.name, startup=body.startup),
    )
    service.replace_spiral_binder(SpiralBinderID(binder_id), name, startup)
    return Response(status_code=204)


@router.delete("/spiral-binders/{binder_id}", status_code=204, response_class=Response)
def delete_spiral_binder(
    binder_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],
) -> Response:
    service.delete_spiral_binder(SpiralBinderID(binder_id))
    return Response(status_code=204)