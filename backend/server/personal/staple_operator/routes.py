"""Staple operator catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.personal.staple_operator import StapleOperatorCatalog, StapleOperatorID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_staple_operator_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.personal.dto import OperatorDto, OperatorWriteDto
from backend.server.personal.mapping import operator_from_write_dto, operator_to_dto

router = APIRouter()


def _require_body_id_matches_path(path_id: int, body_id: int) -> None:
    if body_id != path_id:
        raise HTTPException(
            status_code=400,
            detail="id в теле запроса должен совпадать с id в пути",
        )


@router.get("/staple-operators", response_model=list[OperatorDto])
def list_staple_operator(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> list[OperatorDto]:
    return [operator_to_dto(row) for row in service.staple_operators()]


@router.get("/staple-operators/{operator_id}", response_model=OperatorDto)
def get_staple_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> OperatorDto:
    return operator_to_dto(service.staple_operator(StapleOperatorID(operator_id)))


@router.post("/staple-operators", response_model=CreatedIdDto)
def create_staple_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> CreatedIdDto:
    name, salary = operator_from_write_dto(body)
    new_id = service.create_staple_operator(name, salary)
    return CreatedIdDto(id=new_id.value)


@router.put("/staple-operators/{operator_id}", status_code=204, response_class=Response)
def replace_staple_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],

) -> Response:
    _require_body_id_matches_path(operator_id, body.id)
    name, salary = operator_from_write_dto(
        OperatorWriteDto(
            name=body.name,
            salary_by_operation=body.salary_by_operation,
        ),
    )
    service.replace_staple_operator(StapleOperatorID(operator_id), name, salary)
    return Response(status_code=204)


@router.delete("/staple-operators/{operator_id}", status_code=204, response_class=Response)
def delete_staple_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> Response:
    service.delete_staple_operator(StapleOperatorID(operator_id))
    return Response(status_code=204)