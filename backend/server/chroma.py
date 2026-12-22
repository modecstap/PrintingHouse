"""Protected chroma catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.chroma import ChromaCatalog
from backend.server.catalog_mapping import chroma_from_dto, chroma_to_dto
from backend.server.dependencies import (
    get_chroma_catalog,
    get_chroma_catalog_and_session,
    get_db_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.schemas import ChromaDto

__all__ = [
    "list_chroma",
    "create_chroma",
    "delete_chroma",
]

router = APIRouter(prefix="/api/chroma", tags=["chroma"])


@router.get("", response_model=list[ChromaDto])
def list_chroma(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[ChromaCatalog, Depends(get_chroma_catalog)],
) -> list[ChromaDto]:
    """Returns every stored chroma row with a non-empty name.

    :param service: the service.

    :return: the list[ChromaDto] result.
    """
    return [chroma_to_dto(row) for row in service.chroma_rows()]


@router.post("", status_code=204, response_class=Response)
def create_chroma(
    body: ChromaDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[ChromaCatalog, Depends(get_chroma_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Inserts a new chroma row identified by its field values.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.create_chroma(chroma_from_dto(body))
    session.commit()
    return Response(status_code=204)


@router.delete("", status_code=204, response_class=Response)
def delete_chroma(
    body: Annotated[ChromaDto, Body()],
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[ChromaCatalog, Session],
        Depends(get_chroma_catalog_and_session),
    ],
) -> Response:
    """Removes the catalog row matching this name and CMYK fills.

    :param body: the chroma value to delete.
    :param deps: catalog service and session.

    :return: the Response result.
    """
    catalog, session = deps
    catalog.delete_chroma(chroma_from_dto(body))
    session.commit()
    return Response(status_code=204)