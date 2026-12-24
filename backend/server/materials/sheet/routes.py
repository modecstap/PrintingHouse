"""Sheet catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from backend.new_core.materials.sheet import SheetCatalog, SheetID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_sheet_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.materials.sheet.dto import SheetDto, SheetReadDto
from backend.server.materials.sheet.mapping import (
    sheet_from_write_dto,
    sheet_to_read_dto,
)

router = APIRouter()


@router.get("/sheets", response_model=list[SheetReadDto])
def list_sheets(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> list[SheetReadDto]:
    """Returns every stored sheet.

    :param service: the service.

    :return: the list[SheetReadDto] result.
    """
    return [sheet_to_read_dto(row) for row in service.sheets()]


@router.get("/sheets/{sheet_id}", response_model=SheetReadDto)
def get_sheet(
    sheet_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> SheetReadDto:
    """Returns one sheet by id.

    :param sheet_id: id of the sheet.
    :param service: the service.

    :return: the SheetReadDto result.
    """
    return sheet_to_read_dto(service.sheet(SheetID(sheet_id)))


@router.post("/sheets", response_model=CreatedIdDto)
def create_sheet(
    body: SheetDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> CreatedIdDto:
    """Inserts a new sheet and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    paper, sheet_format = sheet_from_write_dto(body)
    new_id = service.create_sheet(paper, sheet_format)
    return CreatedIdDto(id=new_id.value)


@router.put("/sheets/{sheet_id}", status_code=204, response_class=Response)
def replace_sheet(
    sheet_id: int,
    body: SheetDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],

) -> Response:
    """Replaces non-id fields of an existing sheet.

    :param sheet_id: id of the sheet.
    :param body: request body payload.
    :return: the Response result.
    """
    paper, sheet_format = sheet_from_write_dto(body)
    service.replace_sheet(SheetID(sheet_id), paper, sheet_format)
    return Response(status_code=204)


@router.delete("/sheets/{sheet_id}", status_code=204, response_class=Response)
def delete_sheet(
    sheet_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> Response:
    """Removes a sheet.

    :param sheet_id: id of the sheet.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_sheet(SheetID(sheet_id))
    return Response(status_code=204)