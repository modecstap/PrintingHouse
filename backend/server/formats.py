"""Protected format catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.application_services.format.catalog import FormatCatalog
from backend.server.catalog_mapping import format_from_dto, format_to_dto
from backend.server.dependencies import (
    get_db_session,
    get_format_catalog,
    get_format_catalog_and_session,
    require_user,
)
from backend.server.schemas import CreatedIdDto, FormatDto

__all__ = [
    "list_formats",
    "create_format",
    "delete_format",
]

router = APIRouter(prefix="/api/formats", tags=["formats"])


@router.get("", response_model=list[FormatDto])
def list_formats(
    _user: Annotated[str, Depends(require_user)],
    service: Annotated[FormatCatalog, Depends(get_format_catalog)],
) -> list[FormatDto]:
    """Returns every stored format row, including empty names.

    :param service: the service.

    :return: the list[FormatDto] result.
    """
    return [format_to_dto(row) for row in service.formats()]


@router.post("", response_model=CreatedIdDto)
def create_format(
    body: FormatDto,
    _user: Annotated[str, Depends(require_user)],
    service: Annotated[FormatCatalog, Depends(get_format_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new format row and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    new_id = service.create_format(format_from_dto(body))
    session.commit()
    return CreatedIdDto(id=new_id)


@router.delete("", status_code=204, response_class=Response)
def delete_format(
    body: Annotated[FormatDto, Body()],
    _user: Annotated[str, Depends(require_user)],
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