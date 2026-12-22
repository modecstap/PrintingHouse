"""Protected format catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.format import FormatCatalog
from backend.server.catalog_mapping import format_from_dto, format_to_dto
from backend.server.dependencies import (
    get_db_session,
    get_format_catalog,
    get_format_catalog_and_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.schemas import FormatDto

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
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Inserts a new format row identified by its field values.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.create_format(format_from_dto(body))
    session.commit()
    return Response(status_code=204)


@router.delete("", status_code=204, response_class=Response)
def delete_format(
    body: Annotated[FormatDto, Body()],
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[FormatCatalog, Session],
        Depends(get_format_catalog_and_session),
    ],
) -> Response:
    """Removes the catalog row matching this name, height, and width.

    :param body: the format triple to delete.
    :param deps: catalog service and session.

    :return: the Response result.
    """
    catalog, session = deps
    catalog.delete_format(format_from_dto(body))
    session.commit()
    return Response(status_code=204)