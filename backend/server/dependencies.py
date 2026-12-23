"""FastAPI dependencies for DB sessions and application services."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.auth import AuthConfig, CredentialsError, username_from_token
from backend.auth.errors import UnknownRole
from backend.auth.roles import ENGINEER, SALES_MANAGER, parse_user_role
from backend.new_core.pricing import BindingEstimateFactory, PricingStrategyFactory
from backend.new_core.equipment.cutter import CutterCatalog
from backend.new_core.equipment.laminator import LaminatorCatalog
from backend.new_core.equipment.printer import PrinterCatalog
from backend.new_core.chroma import ChromaCatalog
from backend.new_core.coating import CoatingCatalog
from backend.new_core.edges import EdgesCatalog
from backend.new_core.format import FormatCatalog
from backend.new_core.materials.film import FilmCatalog
from backend.new_core.materials.glue import GlueCatalog, GlueFactory
from backend.new_core.materials.sheet import SheetCatalog
from backend.new_core.materials.spring import SpringCatalog
from backend.new_core.materials.staple import StapleCatalog, StapleFactory
from backend.new_core.equipment.glue_binder import GlueBinderCatalog, GlueBinderFactory
from backend.new_core.equipment.spiral_binder import (
    SpiralBinderCatalog,
    SpiralBinderFactory,
)
from backend.new_core.equipment.staple_binder import (
    StapleBinderCatalog,
    StapleBinderFactory,
)
from backend.new_core.personal.glue_operator import GlueOperatorCatalog, GlueOperatorFactory
from backend.new_core.personal.spiral_operator import (
    SpiralOperatorCatalog,
    SpiralOperatorFactory,
)
from backend.new_core.personal.staple_operator import (
    StapleOperatorCatalog,
    StapleOperatorFactory,
)
from backend.new_core.personal.cutter_operator import (
    CutterOperatorCatalog,
    CutterOperatorFactory,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperatorCatalog,
    DieCutterOperatorFactory,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperatorCatalog,
    LaminatorOperatorFactory,
)
from backend.new_core.personal.press_operator import (
    PressOperatorCatalog,
    PressOperatorFactory,
)
from backend.new_core.equipment.cutter import CutterFactory
from backend.new_core.equipment.laminator import LaminatorFactory
from backend.new_core.equipment.printer import PrinterFactory
from backend.new_core.materials.film import FilmFactory
from backend.new_core.materials.sheet import SheetFactory
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.order import OrderFactory, OrderService
from backend.new_core.base_markup import BaseMarkupService
from backend.new_core.reference import ReferenceOrderService
from backend.storage.database import Database
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.coating.coating_repository import SqlCoatingRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.glue_repository import SqlGlueRepository
from backend.storage.materials.staple_repository import SqlStapleRepository
from backend.storage.equipment.glue_binder_repository import SqlGlueBinderRepository
from backend.storage.equipment.spiral_binder_repository import SqlSpiralBinderRepository
from backend.storage.equipment.staple_binder_repository import SqlStapleBinderRepository
from backend.storage.personal.glue_operator_repository import SqlGlueOperatorRepository
from backend.storage.personal.spiral_operator_repository import SqlSpiralOperatorRepository
from backend.storage.personal.staple_operator_repository import SqlStapleOperatorRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import (
    SqlLaminatorRepository,
)
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.personal.cutter_operator_repository import (
    SqlCutterOperatorRepository,
)
from backend.storage.personal.die_cutter_operator_repository import (
    SqlDieCutterOperatorRepository,
)
from backend.storage.personal.laminator_operator_repository import (
    SqlLaminatorOperatorRepository,
)
from backend.storage.personal.press_operator_repository import (
    SqlPressOperatorRepository,
)
from backend.storage.base_markup.repository import SqlBaseMarkupRepository
from backend.storage.reference.repository import SqlReferenceRepository
from backend.storage.user.repository import SqlUserRepository

__all__ = [
    "get_database",
    "get_auth_config",
    "get_db_session",
    "get_user_store",
    "get_order_service",
    "get_reference_service",
    "get_base_markup_service",
    "get_printer_catalog",
    "get_laminator_catalog",
    "get_cutter_catalog",
    "get_film_catalog",
    "get_spring_catalog",
    "get_sheet_catalog",
    "get_edges_catalog",
    "get_edges_catalog_and_session",
    "get_chroma_catalog",
    "get_chroma_catalog_and_session",
    "get_coating_catalog",
    "get_coating_catalog_and_session",
    "get_format_catalog",
    "get_format_catalog_and_session",
    "get_press_operator_catalog",
    "get_laminator_operator_catalog",
    "get_cutter_operator_catalog",
    "get_die_cut_operator_catalog",
    "get_printer_catalog_and_session",
    "get_laminator_catalog_and_session",
    "get_cutter_catalog_and_session",
    "get_film_catalog_and_session",
    "get_spring_catalog_and_session",
    "get_sheet_catalog_and_session",
    "get_press_operator_catalog_and_session",
    "get_laminator_operator_catalog_and_session",
    "get_cutter_operator_catalog_and_session",
    "get_die_cut_operator_catalog_and_session",
    "get_staple_catalog",
    "get_glue_catalog",
    "get_staple_binder_catalog",
    "get_glue_binder_catalog",
    "get_spiral_binder_catalog",
    "get_staple_operator_catalog",
    "get_glue_operator_catalog",
    "get_spiral_operator_catalog",
    "get_staple_catalog_and_session",
    "get_glue_catalog_and_session",
    "get_staple_binder_catalog_and_session",
    "get_glue_binder_catalog_and_session",
    "get_spiral_binder_catalog_and_session",
    "get_staple_operator_catalog_and_session",
    "get_glue_operator_catalog_and_session",
    "get_spiral_operator_catalog_and_session",
    "require_user",
    "stored_user_role",
    "require_roles",
    "require_engineer",
    "require_sales_or_engineer",
]

_bearer = HTTPBearer(auto_error=False)


def get_database(request: Request) -> Database:
    """Returns the app database handle.

    :param request: incoming request data.

    :return: the Database result.
    """
    return request.app.state.database


def get_auth_config(request: Request) -> AuthConfig:
    """Returns JWT settings stored on the app.

    :param request: incoming request data.

    :return: the AuthConfig result.
    """
    return request.app.state.auth_config


def get_db_session(
    database: Annotated[Database, Depends(get_database)],
) -> Generator[Session]:
    """Opens one SQLAlchemy session per request.

    Commits after the handler returns successfully; rolls back and re-raises on
    any exception (including :class:`fastapi.HTTPException`).

    :param database: the database.

    :return: the Generator[Session] result.
    """
    session = database.session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_user_store(
    session: Annotated[Session, Depends(get_db_session)],
) -> SqlUserRepository:
    """Returns the SQL user repository for this request.

    :param session: database session.

    :return: the SqlUserRepository result.
    """
    return SqlUserRepository(session)


def get_order_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> OrderService:
    """Builds :class:`OrderService` for this request.

    :param session: database session.

    :return: the OrderService result.
    """
    orders = SqlOrderRepository(session)
    cutters = SqlCutterRepository(session)
    films = SqlFilmRepository(session)
    laminators = SqlLaminatorRepository(session)
    return OrderService(
        orders,
        OrderFactory(orders),
        PricingStrategyFactory(
            SqlPrinterRepository(session),
            SqlPressOperatorRepository(session),
            laminators,
            SqlLaminatorOperatorRepository(session),
            cutters,
            SqlCutterOperatorRepository(session),
            SqlDieCutterOperatorRepository(session),
            films,
        ),
        BindingEstimateFactory(
            SqlStapleRepository(session),
            SqlStapleOperatorRepository(session),
            SqlStapleBinderRepository(session),
            SqlGlueRepository(session),
            SqlGlueOperatorRepository(session),
            SqlGlueBinderRepository(session),
            SqlSpringRepository(session),
            SqlSpiralOperatorRepository(session),
            SqlSpiralBinderRepository(session),
        ),
        SqlReferenceRepository(session),
        cutters,
        films,
        laminators,
    )


def get_reference_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> ReferenceOrderService:
    """Builds :class:`ReferenceOrderService` for this request.

    :param session: database session.

    :return: the ReferenceOrderService result.
    """
    return ReferenceOrderService(
        SqlReferenceRepository(session),
        SqlOrderRepository(session),
    )


def get_base_markup_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> BaseMarkupService:
    """Builds :class:`BaseMarkupService` for this request.

    :param session: database session.

    :return: the BaseMarkupService result.
    """
    return BaseMarkupService(SqlBaseMarkupRepository(session))


def get_printer_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> PrinterCatalog:
    """Builds :class:`PrinterCatalog` for this request.

    :param session: database session.

    :return: the PrinterCatalog result.
    """
    printers = SqlPrinterRepository(session)
    return PrinterCatalog(printers, PrinterFactory(printers))


def get_laminator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> LaminatorCatalog:
    """Builds :class:`LaminatorCatalog` for this request.

    :param session: database session.

    :return: the LaminatorCatalog result.
    """
    laminators = SqlLaminatorRepository(session)
    return LaminatorCatalog(laminators, LaminatorFactory(laminators))


def get_cutter_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> CutterCatalog:
    """Builds :class:`CutterCatalog` for this request.

    :param session: database session.

    :return: the CutterCatalog result.
    """
    cutters = SqlCutterRepository(session)
    return CutterCatalog(cutters, CutterFactory(cutters))


def get_film_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> FilmCatalog:
    """Builds :class:`FilmCatalog` for this request.

    :param session: database session.

    :return: the FilmCatalog result.
    """
    films = SqlFilmRepository(session)
    coatings = SqlCoatingRepository(session)
    return FilmCatalog(films, FilmFactory(films), coatings)


def get_spring_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> SpringCatalog:
    """Builds :class:`SpringCatalog` for this request.

    :param session: database session.

    :return: the SpringCatalog result.
    """
    springs = SqlSpringRepository(session)
    return SpringCatalog(springs, SpringFactory(springs))


def get_sheet_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> SheetCatalog:
    """Builds :class:`SheetCatalog` for this request.

    :param session: database session.

    :return: the SheetCatalog result.
    """
    sheets = SqlSheetRepository(session)
    return SheetCatalog(sheets, SheetFactory(sheets))


def get_edges_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> EdgesCatalog:
    """Builds :class:`EdgesCatalog` for this request.

    :param session: database session.

    :return: the EdgesCatalog result.
    """
    return EdgesCatalog(SqlEdgesRepository(session))


def get_chroma_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> ChromaCatalog:
    """Builds :class:`ChromaCatalog` for this request.

    :param session: database session.

    :return: the ChromaCatalog result.
    """
    return ChromaCatalog(SqlChromaRepository(session))


def get_coating_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> CoatingCatalog:
    """Builds :class:`CoatingCatalog` for this request.

    :param session: database session.

    :return: the CoatingCatalog result.
    """
    return CoatingCatalog(SqlCoatingRepository(session))


def get_format_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> FormatCatalog:
    """Builds :class:`FormatCatalog` for this request.

    :param session: database session.

    :return: the FormatCatalog result.
    """
    return FormatCatalog(SqlFormatRepository(session))


def get_press_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> PressOperatorCatalog:
    """Builds :class:`PressOperatorCatalog` for this request.

    :param session: database session.

    :return: the PressOperatorCatalog result.
    """
    press_operators = SqlPressOperatorRepository(session)
    return PressOperatorCatalog(
        press_operators,
        PressOperatorFactory(press_operators),
    )


def get_laminator_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> LaminatorOperatorCatalog:
    """Builds :class:`LaminatorOperatorCatalog` for this request.

    :param session: database session.

    :return: the LaminatorOperatorCatalog result.
    """
    laminator_operators = SqlLaminatorOperatorRepository(session)
    return LaminatorOperatorCatalog(
        laminator_operators,
        LaminatorOperatorFactory(laminator_operators),
    )


def get_cutter_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> CutterOperatorCatalog:
    """Builds :class:`CutterOperatorCatalog` for this request.

    :param session: database session.

    :return: the CutterOperatorCatalog result.
    """
    cutter_operators = SqlCutterOperatorRepository(session)
    return CutterOperatorCatalog(
        cutter_operators,
        CutterOperatorFactory(cutter_operators),
    )


def get_die_cut_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> DieCutterOperatorCatalog:
    """Builds :class:`DieCutterOperatorCatalog` for this request.

    :param session: database session.

    :return: the DieCutterOperatorCatalog result.
    """
    die_cut_operators = SqlDieCutterOperatorRepository(session)
    return DieCutterOperatorCatalog(
        die_cut_operators,
        DieCutterOperatorFactory(die_cut_operators),
    )


def get_printer_catalog_and_session(
    catalog: Annotated[PrinterCatalog, Depends(get_printer_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[PrinterCatalog, Session]:
    """Returns printer catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[PrinterCatalog, Session] result.
    """
    return catalog, session


def get_laminator_catalog_and_session(
    catalog: Annotated[LaminatorCatalog, Depends(get_laminator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[LaminatorCatalog, Session]:
    """Returns laminator catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[LaminatorCatalog, Session] result.
    """
    return catalog, session


def get_cutter_catalog_and_session(
    catalog: Annotated[CutterCatalog, Depends(get_cutter_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[CutterCatalog, Session]:
    """Returns cutter catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[CutterCatalog, Session] result.
    """
    return catalog, session


def get_film_catalog_and_session(
    catalog: Annotated[FilmCatalog, Depends(get_film_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[FilmCatalog, Session]:
    """Returns film catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[FilmCatalog, Session] result.
    """
    return catalog, session


def get_spring_catalog_and_session(
    catalog: Annotated[SpringCatalog, Depends(get_spring_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[SpringCatalog, Session]:
    """Returns spring catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[SpringCatalog, Session] result.
    """
    return catalog, session


def get_edges_catalog_and_session(
    catalog: Annotated[EdgesCatalog, Depends(get_edges_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[EdgesCatalog, Session]:
    """Returns edges catalog and request session for delete routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[EdgesCatalog, Session] result.
    """
    return catalog, session


def get_chroma_catalog_and_session(
    catalog: Annotated[ChromaCatalog, Depends(get_chroma_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[ChromaCatalog, Session]:
    """Returns chroma catalog and request session for delete routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[ChromaCatalog, Session] result.
    """
    return catalog, session


def get_coating_catalog_and_session(
    catalog: Annotated[CoatingCatalog, Depends(get_coating_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[CoatingCatalog, Session]:
    """Returns coating catalog and request session for delete routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[CoatingCatalog, Session] result.
    """
    return catalog, session


def get_format_catalog_and_session(
    catalog: Annotated[FormatCatalog, Depends(get_format_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[FormatCatalog, Session]:
    """Returns format catalog and request session for mutating routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[FormatCatalog, Session] result.
    """
    return catalog, session


def get_sheet_catalog_and_session(
    catalog: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[SheetCatalog, Session]:
    """Returns sheet catalog and request session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[SheetCatalog, Session] result.
    """
    return catalog, session


def get_press_operator_catalog_and_session(
    catalog: Annotated[
        PressOperatorCatalog,
        Depends(get_press_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[PressOperatorCatalog, Session]:
    """Returns press operator catalog and session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[PressOperatorCatalog, Session] result.
    """
    return catalog, session


def get_laminator_operator_catalog_and_session(
    catalog: Annotated[
        LaminatorOperatorCatalog,
        Depends(get_laminator_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[LaminatorOperatorCatalog, Session]:
    """Returns laminator operator catalog and session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[LaminatorOperatorCatalog, Session] result.
    """
    return catalog, session


def get_cutter_operator_catalog_and_session(
    catalog: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[CutterOperatorCatalog, Session]:
    """Returns cutter operator catalog and session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[CutterOperatorCatalog, Session] result.
    """
    return catalog, session


def get_die_cut_operator_catalog_and_session(
    catalog: Annotated[
        DieCutterOperatorCatalog,
        Depends(get_die_cut_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[DieCutterOperatorCatalog, Session]:
    """Returns die-cut operator catalog and session for replace routes.

    :param catalog: the catalog.
    :param session: database session.

    :return: the tuple[DieCutterOperatorCatalog, Session] result.
    """
    return catalog, session


def get_staple_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> StapleCatalog:
    """Builds StapleCatalog for this request."""
    staples = SqlStapleRepository(session)
    return StapleCatalog(staples, StapleFactory(staples))


def get_glue_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> GlueCatalog:
    """Builds GlueCatalog for this request."""
    glues = SqlGlueRepository(session)
    return GlueCatalog(glues, GlueFactory(glues))


def get_staple_binder_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> StapleBinderCatalog:
    """Builds StapleBinderCatalog for this request."""
    binders = SqlStapleBinderRepository(session)
    return StapleBinderCatalog(binders, StapleBinderFactory(binders))


def get_glue_binder_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> GlueBinderCatalog:
    """Builds GlueBinderCatalog for this request."""
    binders = SqlGlueBinderRepository(session)
    return GlueBinderCatalog(binders, GlueBinderFactory(binders))


def get_spiral_binder_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> SpiralBinderCatalog:
    """Builds SpiralBinderCatalog for this request."""
    binders = SqlSpiralBinderRepository(session)
    return SpiralBinderCatalog(binders, SpiralBinderFactory(binders))


def get_staple_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> StapleOperatorCatalog:
    """Builds StapleOperatorCatalog for this request."""
    operators = SqlStapleOperatorRepository(session)
    return StapleOperatorCatalog(operators, StapleOperatorFactory(operators))


def get_glue_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> GlueOperatorCatalog:
    """Builds GlueOperatorCatalog for this request."""
    operators = SqlGlueOperatorRepository(session)
    return GlueOperatorCatalog(operators, GlueOperatorFactory(operators))


def get_spiral_operator_catalog(
    session: Annotated[Session, Depends(get_db_session)],
) -> SpiralOperatorCatalog:
    """Builds SpiralOperatorCatalog for this request."""
    operators = SqlSpiralOperatorRepository(session)
    return SpiralOperatorCatalog(operators, SpiralOperatorFactory(operators))


def get_staple_catalog_and_session(
    catalog: Annotated[StapleCatalog, Depends(get_staple_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[StapleCatalog, Session]:
    """Returns staple catalog and session for replace routes."""
    return catalog, session


def get_glue_catalog_and_session(
    catalog: Annotated[GlueCatalog, Depends(get_glue_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[GlueCatalog, Session]:
    """Returns glue catalog and session for replace routes."""
    return catalog, session


def get_staple_binder_catalog_and_session(
    catalog: Annotated[StapleBinderCatalog, Depends(get_staple_binder_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[StapleBinderCatalog, Session]:
    """Returns staple binder catalog and session for replace routes."""
    return catalog, session


def get_glue_binder_catalog_and_session(
    catalog: Annotated[GlueBinderCatalog, Depends(get_glue_binder_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[GlueBinderCatalog, Session]:
    """Returns glue binder catalog and session for replace routes."""
    return catalog, session


def get_spiral_binder_catalog_and_session(
    catalog: Annotated[SpiralBinderCatalog, Depends(get_spiral_binder_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[SpiralBinderCatalog, Session]:
    """Returns spiral binder catalog and session for replace routes."""
    return catalog, session


def get_staple_operator_catalog_and_session(
    catalog: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[StapleOperatorCatalog, Session]:
    """Returns staple operator catalog and session for replace routes."""
    return catalog, session


def get_glue_operator_catalog_and_session(
    catalog: Annotated[GlueOperatorCatalog, Depends(get_glue_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[GlueOperatorCatalog, Session]:
    """Returns glue operator catalog and session for replace routes."""
    return catalog, session


def get_spiral_operator_catalog_and_session(
    catalog: Annotated[SpiralOperatorCatalog, Depends(get_spiral_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> tuple[SpiralOperatorCatalog, Session]:
    """Returns spiral operator catalog and session for replace routes."""
    return catalog, session


def require_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer),
    ],
    auth_config: Annotated[AuthConfig, Depends(get_auth_config)],
) -> str:
    """Validates Bearer JWT and returns the username.

    :param credentials: username and password.
    :param auth_config: the auth config.

    :raises HTTPException: 401 when credentials are missing or invalid.

    :return: the str result.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return username_from_token(credentials.credentials, auth_config)
    except CredentialsError as exc:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def stored_user_role(
    username: str,
    store: SqlUserRepository,
) -> str:
    """Resolves and validates the role stored for ``username``.

    :param username: authenticated username from JWT.
    :param store: user persistence store.

    :raises HTTPException: 401 when the user is missing; 403 when the role is unknown.

    :return: a known role string.
    """
    user = store.get_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return parse_user_role(user.role)
    except UnknownRole:
        raise HTTPException(
            status_code=403,
            detail="Неизвестная роль пользователя",
        ) from None


def require_roles(*allowed: str):
    """Builds a dependency that allows only listed roles on protected routes.

    :param allowed: role literals permitted for the route.

    :return: FastAPI dependency callable returning the authenticated username.
    """
    allowed_set = frozenset(allowed)

    def dependency(
        username: Annotated[str, Depends(require_user)],
        store: Annotated[SqlUserRepository, Depends(get_user_store)],
    ) -> str:
        role = stored_user_role(username, store)
        if role not in allowed_set:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        return username

    return dependency


require_engineer = require_roles(ENGINEER)
require_sales_or_engineer = require_roles(ENGINEER, SALES_MANAGER)
