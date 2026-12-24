"""Protected reference HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from backend.new_core.reference import ReferenceOrderService
from backend.new_core.materials.sheet import SheetRepository
from backend.server.dependencies import (
    get_reference_service,
    get_sheet_repository,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.order.dto import OrderDto
from backend.server.order.mapping import order_to_dto
from backend.server.reference.dto import ReferenceDto
from backend.server.reference.mapping import reference_from_dto, reference_to_dto

__all__ = [
    "list_references",
    "list_reference_orders",
    "save_reference",
]

router = APIRouter(prefix="/api/references", tags=["references"])


@router.get("", response_model=list[ReferenceDto])
def list_references(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[ReferenceOrderService, Depends(get_reference_service)],
) -> list[ReferenceDto]:
    """Returns every stored reference.

    :param service: the service.

    :return: the list[ReferenceDto] result.
    """
    return [reference_to_dto(row) for row in service.references()]


@router.get("/orders", response_model=list[OrderDto])
def list_reference_orders(
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[ReferenceOrderService, Depends(get_reference_service)],
    sheets: Annotated[SheetRepository, Depends(get_sheet_repository)],
) -> list[OrderDto]:
    """Returns orders linked to references.

    :param service: the service.

    :return: the list[OrderDto] result.
    """
    return [
        order_to_dto(order, sheets) for order in service.reference_orders()
    ]


@router.post("", status_code=204, response_class=Response)
def save_reference(
    body: ReferenceDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[ReferenceOrderService, Depends(get_reference_service)],
) -> Response:
    """Stores a new reference row.

    :param body: request body payload.
    :param service: the service.
    :return: the Response result.
    """
    service.save(reference_from_dto(body))
    return Response(status_code=204)