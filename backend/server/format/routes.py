"""Protected format catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response

from backend.new_core.format import FormatCatalog
from backend.server.dependencies import (
    get_format_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.format.dto import FormatDto
from backend.server.format.mapping import format_from_dto, format_to_dto

__all__ = [
    "list_formats",
    "create_format",
    "delete_format",
]

router = APIRouter(prefix="/api/formats", tags=["formats"])


@router.get("", response_model=list[FormatDto])
def list_formats(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FormatCatalog, Depends(get_format_catalog)],
) -> list[FormatDto]:
    """Returns every stored format row, including empty names.

    :param service: the service.

    :return: the list[FormatDto] result.
    """
    return [format_to_dto(row) for row in service.formats()]


@router.post("", status_code=204, response_class=Response)
def create_format(
    body: FormatDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FormatCatalog, Depends(get_format_catalog)],
) -> Response:
    """Inserts a new format row identified by its field values.

    :param body: request body payload.
    :param service: the service.
    :return: the Response result.
    """
    service.create_format(format_from_dto(body))
    return Response(status_code=204)


@router.delete("", status_code=204, response_class=Response)
def delete_format(
    body: Annotated[FormatDto, Body()],
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FormatCatalog, Depends(get_format_catalog)],
) -> Response:
    """Removes the catalog row matching this name, height, and width.

    :param body: the format triple to delete.
    :param service: the service.

    :return: the Response result.
    """
    service.delete_format(format_from_dto(body))
    return Response(status_code=204)