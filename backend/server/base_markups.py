"""Protected base-markups HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.base_markup import BaseMarkupService
from backend.server.dependencies import (
    get_base_markup_service,
    get_db_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.mapping import base_markups_from_dto, base_markups_to_dto
from backend.server.schemas import BaseMarkupsDto

__all__ = [
    "get_base_markups",
    "save_base_markups",
]

router = APIRouter(prefix="/api/base-markups", tags=["base-markups"])


@router.get("", response_model=BaseMarkupsDto)
def get_base_markups(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[BaseMarkupService, Depends(get_base_markup_service)],
) -> BaseMarkupsDto:
    """Returns company-wide default markup percents.

    :param service: the service.

    :return: the BaseMarkupsDto result.
    """
    return base_markups_to_dto(service.load())


@router.put("", status_code=204, response_class=Response)
def save_base_markups(
    body: BaseMarkupsDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[BaseMarkupService, Depends(get_base_markup_service)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Upserts the company-wide default markup triple.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.save(base_markups_from_dto(body))
    session.commit()
    return Response(status_code=204)