"""Printer catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from backend.new_core.equipment.printer import PrinterCatalog, PrinterID
from backend.server.created_id import CreatedIdDto
from backend.server.dependencies import (
    get_printer_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.equipment.printer.dto import PrinterDto, PrinterWriteDto
from backend.server.equipment.printer.mapping import (
    printer_from_write_dto,
    printer_to_dto,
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


@router.get("/printers", response_model=list[PrinterDto])
def list_printers(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[PrinterCatalog, Depends(get_printer_catalog)],
) -> list[PrinterDto]:
    """Returns every stored printer.

    :param service: the service.

    :return: the list[PrinterDto] result.
    """
    return [printer_to_dto(row) for row in service.printers()]


@router.get("/printers/{printer_id}", response_model=PrinterDto)
def get_printer(
    printer_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[PrinterCatalog, Depends(get_printer_catalog)],
) -> PrinterDto:
    """Returns one printer by id.

    :param printer_id: id of the printer.
    :param service: the service.

    :return: the PrinterDto result.
    """
    return printer_to_dto(service.printer(PrinterID(printer_id)))


@router.post("/printers", response_model=CreatedIdDto)
def create_printer(
    body: PrinterWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[PrinterCatalog, Depends(get_printer_catalog)],
) -> CreatedIdDto:
    """Inserts a new printer and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :return: the CreatedIdDto result.
    """
    name, prices = printer_from_write_dto(body)
    new_id = service.create_printer(name, prices)
    return CreatedIdDto(id=new_id.value)


@router.put("/printers/{printer_id}", status_code=204, response_class=Response)
def replace_printer(
    printer_id: int,
    body: PrinterDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[PrinterCatalog, Depends(get_printer_catalog)],

) -> Response:
    """Replaces non-id fields of an existing printer.

    :param printer_id: id of the printer.
    :param body: request body payload.
    :return: the Response result.
    """
    _require_body_id_matches_path(printer_id, body.id)
    name, prices = printer_from_write_dto(body)
    service.replace_printer(PrinterID(printer_id), name, prices)
    return Response(status_code=204)


@router.delete("/printers/{printer_id}",
               status_code=204, response_class=Response)
def delete_printer(
    printer_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[PrinterCatalog, Depends(get_printer_catalog)],
) -> Response:
    """Removes a printer.

    :param printer_id: id of the printer.
    :param service: the service.
    :return: the Response result.
    """
    service.delete_printer(PrinterID(printer_id))
    return Response(status_code=204)