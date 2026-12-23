"""FastAPI application factory and uvicorn serve."""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Sequence

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response

from backend.auth import AuthConfig
from backend.new_core.order import OrderIdAllocationFailed
from backend.new_core.errors import CatalogIdOccupied, CatalogNotFound, StillReferenced
from backend.new_core.order.print_run import UnsupportedRunOperation
from backend.new_core.errors import InvalidInput, InvalidPriceException
from backend.new_core.order import OrderNotFound
from backend.server.auth import router as auth_router
from backend.server.cors import parse_cors_allow_origins
from backend.server.base_markup import router as base_markups_router
from backend.server.chroma import router as chroma_router
from backend.server.coating import router as coatings_router
from backend.server.edges import router as edges_router
from backend.server.format import router as formats_router
from backend.server.equipment import router as equipment_router
from backend.server.materials import router as materials_router
from backend.server.order import router as orders_router
from backend.server.reference import router as references_router
from backend.server.personal import router as staff_router
from backend.server.server_config import ServerConfig
from backend.storage.database import Database
from backend.storage.db_config import DBConfig

__all__ = [
    "create_app",
    "serve",
]

_logger = logging.getLogger("backend.http")


def _validation_detail(exc: RequestValidationError) -> str:
    """Builds one detail string from request validation errors.

    :param exc: the validation error from FastAPI.

    :return: semicolon-separated field paths and messages.
    """
    parts: list[str] = []
    for error in exc.errors():
        loc = ".".join(str(part) for part in error.get("loc", ()))
        msg = error.get("msg", "")
        parts.append(f"{loc}: {msg}")
    return "; ".join(parts)


def _add_http_logging_middleware(app: FastAPI) -> None:
    """Registers middleware that logs each HTTP request and response.

    :param app: the FastAPI application to wrap.
    """

    @app.middleware("http")
    async def log_requests(
        request: Request,
        call_next: object,
    ) -> Response:
        """Logs method, path, status, and duration, then returns the response.

        :param request: the incoming HTTP request.
        :param call_next: the next ASGI handler in the stack.

        :return: the downstream response, unchanged.
        """
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        status = response.status_code
        path = request.url.path
        message = (
            f"{request.method} {path} status={status} "
            f"duration_ms={duration_ms:.1f}"
        )
        if 200 <= status < 300:
            _logger.info(message)
        elif 400 <= status < 500:
            _logger.warning(message)
        else:
            _logger.error(message)
        return response


def _register_api_exception_handlers(app: FastAPI) -> None:
    """Registers JSON exception handlers for domain and HTTP errors.

    :param app: the FastAPI application to attach handlers to.
    """

    @app.exception_handler(InvalidInput)
    @app.exception_handler(InvalidPriceException)
    async def unprocessable(_request: Request, exc: Exception) -> JSONResponse:
        """Maps invalid input and price errors to HTTP 422.

        :param exc: the domain error.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(OrderNotFound)
    async def order_not_found(
        _request: Request,
        exc: OrderNotFound,
    ) -> JSONResponse:
        """Maps a missing order to HTTP 404.

        :param exc: the not-found error.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(CatalogNotFound)
    async def catalog_miss(
        _request: Request,
        exc: CatalogNotFound,
    ) -> JSONResponse:
        """Maps a missing catalog row to HTTP 404.

        :param exc: the not-found error from the repository.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(OrderIdAllocationFailed)
    async def order_id_conflict(
        _request: Request,
        exc: OrderIdAllocationFailed,
    ) -> JSONResponse:
        """Maps order id exhaustion to HTTP 409.

        :param exc: the allocation failure.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(CatalogIdOccupied)
    async def catalog_id_conflict(
        _request: Request,
        exc: CatalogIdOccupied,
    ) -> JSONResponse:
        """Maps duplicate catalog ids to HTTP 409, not in-use conflicts.

        :param exc: the occupied-id error.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(StillReferenced)
    async def still_referenced_conflict(
        _request: Request,
        exc: StillReferenced,
    ) -> JSONResponse:
        """Maps delete refused because of live references to HTTP 409.

        :param exc: the still-referenced error.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(UnsupportedRunOperation)
    async def unsupported_operation(
        _request: Request,
        exc: UnsupportedRunOperation,
    ) -> JSONResponse:
        """Maps unsupported run operations to HTTP 400.

        :param exc: the unsupported operation error.

        :return: JSON body with a ``detail`` field.
        """
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(RequestValidationError)
    async def request_validation(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        """Maps request schema validation failures to HTTP 422.

        :param exc: the validation error.

        :return: JSON body with a joined ``detail`` string.
        """
        return JSONResponse(
            status_code=422,
            content={"detail": _validation_detail(exc)},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception(
        _request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        """Maps Starlette HTTP exceptions to a JSON response.

        :param exc: the HTTP exception with status and detail.

        :return: JSON body preserving status, detail, and headers.
        """
        detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": detail},
            headers=exc.headers,
        )


def create_app(
    auth_config: AuthConfig,
    database: Database,
    cors_allow_origins: Sequence[str] = (),
) -> FastAPI:
    """Builds the API application with routers and exception handlers.

    :param auth_config:
    :param database:
    :param cors_allow_origins: allowed ``Origin`` values for CORS; empty disables reflection.

    :return: configured FastAPI instance.
    """
    app = FastAPI(debug=False)
    app.state.auth_config = auth_config
    app.state.database = database

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(cors_allow_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )

    _add_http_logging_middleware(app)
    _register_api_exception_handlers(app)

    app.include_router(auth_router)
    app.include_router(orders_router)
    app.include_router(references_router)
    app.include_router(base_markups_router)
    app.include_router(equipment_router)
    app.include_router(materials_router)
    app.include_router(edges_router)
    app.include_router(chroma_router)
    app.include_router(coatings_router)
    app.include_router(formats_router)
    app.include_router(staff_router)
    return app


async def serve(
    config: ServerConfig,
    *,
    auth_config: AuthConfig | None = None,
    database: Database | None = None,
) -> None:
    """Runs uvicorn until shutdown.

    :param config:
    :param auth_config: when omitted, loads from environment.
    :param database: when omitted, builds from environment.
    """
    if auth_config is None:
        auth_config = AuthConfig.from_env()
    if database is None:
        database = Database(DBConfig.from_env())
    app = create_app(
        auth_config,
        database,
        cors_allow_origins=parse_cors_allow_origins(
            os.getenv("CORS_ALLOW_ORIGINS"),
        ),
    )
    uvicorn_config = uvicorn.Config(
        app,
        host=config.host,
        port=config.port,
        loop="asyncio",
    )
    server = uvicorn.Server(uvicorn_config)
    await server.serve()
