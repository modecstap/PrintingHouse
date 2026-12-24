"""Protected order HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from backend.new_core.order import OrderService
from backend.new_core.order import OrderContent, OrderID
from backend.new_core.materials.sheet import SheetRepository
from backend.server.dependencies import (
    get_order_service,
    get_sheet_repository,
    require_sales_or_engineer,
)
from backend.server.order.dto import (
    OrderDto,
    OrderReportDto,
    OrderWriteDto,
    SaveOrderResponseDto,
)
from backend.server.order.mapping import order_to_dto, report_to_dto
from backend.server.product.mapping import product_from_dto

__all__ = [
    "list_orders",
    "get_order",
    "get_order_report",
    "quote_order",
    "save_order",
    "replace_order",
    "delete_order",
]

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=list[OrderDto])
def list_orders(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
    sheets: Annotated[SheetRepository, Depends(get_sheet_repository)],
    limit: int = 50,
) -> list[OrderDto]:
    """Returns the newest orders up to ``limit``.

    :param service: the service.
    :param limit: the limit.

    :return: the list[OrderDto] result.
    """
    return [order_to_dto(order, sheets) for order in service.get_orders(limit)]


@router.get("/{order_id}", response_model=OrderDto)
def get_order(
    order_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
    sheets: Annotated[SheetRepository, Depends(get_sheet_repository)],
) -> OrderDto:
    """Returns one order by id.

    :param order_id: id of the order.
    :param service: the service.

    :return: the OrderDto result.
    """
    return order_to_dto(service.get_order(OrderID(order_id)), sheets)


@router.get("/{order_id}/report", response_model=OrderReportDto)
def get_order_report(
    order_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderReportDto:
    """Returns the price report for an order.

    :param order_id: id of the order.
    :param service: the service.

    :return: the OrderReportDto result.
    """
    return report_to_dto(service.order_report(OrderID(order_id)))


@router.post("/quote", response_model=OrderReportDto)
def quote_order(
    body: OrderWriteDto,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderReportDto:
    """Prices a product without persisting.

    :param body: request body payload.
    :param service: the service.

    :return: the OrderReportDto result.
    """
    product, productions = product_from_dto(body.product)
    return report_to_dto(service.quote(product, productions, body.count))


@router.post("", response_model=SaveOrderResponseDto)
def save_order(
    body: OrderWriteDto,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> SaveOrderResponseDto:
    """Persists a new order.

    :param body: request body payload.
    :param service: the service.
    :return: the SaveOrderResponseDto result.
    """
    product, productions = product_from_dto(body.product)
    order_id = service.save(product, productions, body.count, body.description)
    return SaveOrderResponseDto(id=order_id.value)


@router.put("/{order_id}", response_model=SaveOrderResponseDto)
def replace_order(
    order_id: int,
    body: OrderWriteDto,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> SaveOrderResponseDto:
    """Replaces an existing order.

    :param order_id: id of the order.
    :param body: request body payload.
    :param service: the service.
    :return: the SaveOrderResponseDto result.
    """
    product, productions = product_from_dto(body.product)
    stored_id = service.replace(
        OrderID(order_id),
        OrderContent(
            product=product,
            count=body.count,
            description=body.description,
            productions=productions,
        ),
    )
    return SaveOrderResponseDto(id=stored_id.value)


@router.delete("/{order_id}", status_code=204, response_class=Response)
def delete_order(
    order_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> Response:
    """Removes an order when no reference points at it.

    :param order_id: id of the order.
    :param service: the service.

    :raises OrderReferenced: if a reference uses this order id.
    :raises OrderNotFound: if the order does not exist.

    :return: empty 204 response.
    """
    service.delete(OrderID(order_id))
    return Response(status_code=204)