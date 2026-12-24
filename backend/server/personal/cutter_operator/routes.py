"""Cutter operator catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.personal.cutter_operator import CutterOperatorCatalog, CutterOperatorID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_cutter_operator_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.personal.dto import OperatorDto, OperatorWriteDto
from backend.server.personal.mapping import operator_from_write_dto, operator_to_dto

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


@router.get("/cutter-operators", response_model=list[OperatorDto])
def list_cutter_operators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> list[OperatorDto]:
    """Returns every cutter operator.

    :param service: the service.

    :return: the list[OperatorDto] result.
    """
    return [operator_to_dto(row) for row in service.cutter_operators()]


@router.get("/cutter-operators/{operator_id}", response_model=OperatorDto)
def get_cutter_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> OperatorDto:
    """Returns one cutter operator by id.

    :param operator_id: id of the operator.
    :param service: the service.

    :return: the OperatorDto result.
    """
    return operator_to_dto(
        service.cutter_operator(
            CutterOperatorID(operator_id)))


@router.post("/cutter-operators", response_model=CreatedIdDto)
def create_cutter_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> CreatedIdDto:
    """Inserts a new cutter operator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, salary = operator_from_write_dto(body)
    new_id = service.create_cutter_operator(name, salary)
    return CreatedIdDto(id=new_id.value)


@router.put("/cutter-operators/{operator_id}",
            status_code=204, response_class=Response)
def replace_cutter_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[CutterOperatorCatalog, Depends(get_cutter_operator_catalog)],

) -> Response:
    """Replaces non-id fields of an existing cutter operator.

    :param operator_id: id of the operator.
    :param body: request body payload.
    :return: the Response result.
    """
    _require_body_id_matches_path(operator_id, body.id)
    name, salary = operator_from_write_dto(
        OperatorWriteDto(
            name=body.name,
            salary_by_operation=body.salary_by_operation,
        ),
    )
    service.replace_cutter_operator(CutterOperatorID(operator_id), name, salary)
    return Response(status_code=204)


@router.delete("/cutter-operators/{operator_id}",
               status_code=204, response_class=Response)
def delete_cutter_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> Response:
    """Removes a cutter operator.

    :param operator_id: id of the operator.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_cutter_operator(CutterOperatorID(operator_id))
    return Response(status_code=204)