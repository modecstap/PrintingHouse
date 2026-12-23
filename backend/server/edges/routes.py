"""Protected edges catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Response

from backend.new_core.edges import EdgesCatalog
from backend.server.dependencies import (
    get_edges_catalog,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.edges.dto import EdgesDto
from backend.server.edges.mapping import edges_from_dto, edges_to_dto

__all__ = [
    "list_edges",
    "create_edges",
    "delete_edges",
]

router = APIRouter(prefix="/api/edges", tags=["edges"])


@router.get("", response_model=list[EdgesDto])
def list_edges(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[EdgesCatalog, Depends(get_edges_catalog)],
) -> list[EdgesDto]:
    """Returns every stored edges row with a non-empty name.

    :param service: the service.

    :return: the list[EdgesDto] result.
    """
    return [edges_to_dto(row) for row in service.edges_rows()]


@router.post("", status_code=204, response_class=Response)
def create_edges(
    body: EdgesDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[EdgesCatalog, Depends(get_edges_catalog)],
) -> Response:
    """Inserts a new edges row identified by its field values.

    :param body: request body payload.
    :param service: the service.
    :return: the Response result.
    """
    service.create_edges(edges_from_dto(body))
    return Response(status_code=204)


@router.delete("", status_code=204, response_class=Response)
def delete_edges(
    body: Annotated[EdgesDto, Body()],
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[EdgesCatalog, Depends(get_edges_catalog)],
) -> Response:
    """Removes the catalog row matching this name, bleeds, and spacing.

    :param body: the edges triple to delete.
    :param service: the service.

    :return: the Response result.
    """
    service.delete_edges(edges_from_dto(body))
    return Response(status_code=204)