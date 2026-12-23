"""Materials catalog area router and paper reference routes."""

from typing import Annotated

from fastapi import APIRouter, Depends

from backend.new_core.materials.sheet import SheetCatalog
from backend.server.dependencies import get_sheet_catalog, require_sales_or_engineer
from backend.server.materials.film.routes import router as film_router
from backend.server.materials.glue.routes import router as glue_router
from backend.server.materials.sheet.routes import router as sheet_router
from backend.server.materials.spring.routes import router as spring_router
from backend.server.materials.staple.routes import router as staple_router

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("/paper-types", response_model=list[str])
def list_paper_types(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> list[str]:
    """Returns unique paper type names across stored sheets.

    :param service: the service.

    :return: the list[str] result.
    """
    return list(service.paper_types())


@router.get("/paper-densities", response_model=list[int])
def list_paper_densities(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> list[int]:
    """Returns unique paper densities across stored sheets.

    :param service: the service.

    :return: the list[int] result.
    """
    return list(service.paper_densities())


router.include_router(film_router)
router.include_router(sheet_router)
router.include_router(spring_router)
router.include_router(staple_router)
router.include_router(glue_router)