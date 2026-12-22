"""Protected coating catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.coating import CoatingCatalog
from backend.server.catalog_mapping import coating_from_dto, coating_to_dto
from backend.server.dependencies import (
    get_coating_catalog,
    get_coating_catalog_and_session,
    get_db_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.schemas import CoatingDto

__all__ = [
    "list_coatings",
    "create_coating",
    "delete_coating",
]

router = APIRouter(prefix="/api/coatings", tags=["coatings"])


@router.get("", response_model=list[CoatingDto])
def list_coatings(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[CoatingCatalog, Depends(get_coating_catalog)],
) -> list[CoatingDto]:
    """Returns every stored coating row.

    :param service: the service.

    :return: the list[CoatingDto] result.
    """
    return [coating_to_dto(row) for row in service.coatings()]


@router.post("", status_code=204, response_class=Response)
def create_coating(
    body: CoatingDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[CoatingCatalog, Depends(get_coating_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Inserts a new coating row identified by its name.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.create_coating(coating_from_dto(body))
    session.commit()
    return Response(status_code=204)


@router.delete("", status_code=204, response_class=Response)
def delete_coating(
    body: Annotated[CoatingDto, Body()],
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[CoatingCatalog, Session],
        Depends(get_coating_catalog_and_session),
    ],
) -> Response:
    """Removes the catalog row matching this coating name.

    :param body: the coating value to delete.
    :param deps: catalog service and session.

    :return: the Response result.
    """
    catalog, session = deps
    catalog.delete_coating(coating_from_dto(body))
    session.commit()
    return Response(status_code=204)