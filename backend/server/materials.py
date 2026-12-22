"""Protected materials catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.new_core.materials.film import FilmCatalog

from backend.new_core.materials.glue import GlueCatalog, GlueID
from backend.new_core.materials.staple import StapleCatalog, StapleID

from backend.new_core.materials.sheet import SheetCatalog
from backend.new_core.materials.spring import SpringCatalog
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.spring import SpringID
from backend.server.catalog_mapping import (
    film_from_write_dto,
    film_replace_from_dto,
    film_to_read_dto,
    sheet_from_write_dto,
    sheet_replace_from_dto,
    sheet_to_read_dto,
    spring_from_write_dto,
    spring_replace_from_dto,
    spring_to_read_dto,
    glue_from_write_dto,
    glue_replace_from_dto,
    glue_to_read_dto,
    staple_from_write_dto,
    staple_replace_from_dto,
    staple_to_read_dto,
)
from backend.server.dependencies import (
    get_db_session,
    get_film_catalog,
    get_film_catalog_and_session,
    get_sheet_catalog,
    get_sheet_catalog_and_session,
    get_spring_catalog,
    get_spring_catalog_and_session,
    get_glue_catalog,
    get_glue_catalog_and_session,
    get_staple_catalog,
    get_staple_catalog_and_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.schemas import (
    CreatedIdDto,
    FilmDto,
    FilmReadDto,
    SheetDto,
    SheetReadDto,
    SpringDto,
    SpringReadDto,
    GlueReadDto,
    GlueWriteDto,
    StapleReadDto,
    StapleWriteDto,
)

__all__ = [
    "list_films",
    "get_film",
    "create_film",
    "replace_film",
    "delete_film",
    "list_springs",
    "get_spring",
    "create_spring",
    "replace_spring",
    "delete_spring",
    "list_paper_types",
    "list_paper_densities",
    "list_film_densities",
    "list_sheets",
    "get_sheet",
    "create_sheet",
    "replace_sheet",
    "delete_sheet",
    "list_staples",
    "get_staple",
    "create_staple",
    "replace_staple",
    "delete_staple",
    "list_glues",
    "get_glue",
    "create_glue",
    "replace_glue",
    "delete_glue",
]

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("/films", response_model=list[FilmReadDto])
def list_films(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> list[FilmReadDto]:
    """Returns every stored film.

    :param service: the service.

    :return: the list[FilmReadDto] result.
    """
    return [film_to_read_dto(row) for row in service.films()]


@router.get("/films/{film_id}", response_model=FilmReadDto)
def get_film(
    film_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> FilmReadDto:
    """Returns one film by id.

    :param film_id: id of the film.
    :param service: the service.

    :return: the FilmReadDto result.
    """
    return film_to_read_dto(service.film(FilmID(film_id)))


@router.post("/films", response_model=CreatedIdDto)
def create_film(
    body: FilmDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new film and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, price, density, coating, kind, packet_format = film_from_write_dto(body)
    new_id = service.create_film(
        name,
        price,
        density,
        coating,
        kind,
        packet_format,
    )
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/films/{film_id}", status_code=204, response_class=Response)
def replace_film(
    film_id: int,
    body: FilmDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[FilmCatalog, Session],
        Depends(get_film_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing film.

    :param film_id: id of the film.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    service.replace_film(film_replace_from_dto(film_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/films/{film_id}", status_code=204, response_class=Response)
def delete_film(
    film_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a film.

    :param film_id: id of the film.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_film(FilmID(film_id))
    session.commit()
    return Response(status_code=204)


@router.get("/springs", response_model=list[SpringReadDto])
def list_springs(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> list[SpringReadDto]:
    """Returns every stored spring.

    :param service: the service.

    :return: the list[SpringReadDto] result.
    """
    return [spring_to_read_dto(row) for row in service.springs()]


@router.get("/springs/{spring_id}", response_model=SpringReadDto)
def get_spring(
    spring_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
) -> SpringReadDto:
    """Returns one spring by id.

    :param spring_id: id of the spring.
    :param service: the service.

    :return: the SpringReadDto result.
    """
    return spring_to_read_dto(service.spring(SpringID(spring_id)))


@router.post("/springs", response_model=CreatedIdDto)
def create_spring(
    body: SpringDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new spring and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, price, kind, length, diameter = spring_from_write_dto(body)
    new_id = service.create_spring(name, price, kind, length, diameter)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/springs/{spring_id}", status_code=204, response_class=Response)
def replace_spring(
    spring_id: int,
    body: SpringDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[SpringCatalog, Session],
        Depends(get_spring_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing spring.

    :param spring_id: id of the spring.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    service.replace_spring(spring_replace_from_dto(spring_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/springs/{spring_id}", status_code=204, response_class=Response)
def delete_spring(
    spring_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpringCatalog, Depends(get_spring_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a spring.

    :param spring_id: id of the spring.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_spring(SpringID(spring_id))
    session.commit()
    return Response(status_code=204)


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


@router.get("/film-densities", response_model=list[int])
def list_film_densities(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[FilmCatalog, Depends(get_film_catalog)],
) -> list[int]:
    """Returns unique film densities across stored films.

    :param service: the service.

    :return: the list[int] result.
    """
    return list(service.film_densities())


@router.get("/sheets", response_model=list[SheetReadDto])
def list_sheets(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> list[SheetReadDto]:
    """Returns every stored sheet.

    :param service: the service.

    :return: the list[SheetReadDto] result.
    """
    return [sheet_to_read_dto(row) for row in service.sheets()]


@router.get("/sheets/{sheet_id}", response_model=SheetReadDto)
def get_sheet(
    sheet_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
) -> SheetReadDto:
    """Returns one sheet by id.

    :param sheet_id: id of the sheet.
    :param service: the service.

    :return: the SheetReadDto result.
    """
    return sheet_to_read_dto(service.sheet(SheetID(sheet_id)))


@router.post("/sheets", response_model=CreatedIdDto)
def create_sheet(
    body: SheetDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new sheet and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    paper, sheet_format = sheet_from_write_dto(body)
    new_id = service.create_sheet(paper, sheet_format)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/sheets/{sheet_id}", status_code=204, response_class=Response)
def replace_sheet(
    sheet_id: int,
    body: SheetDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[SheetCatalog, Session],
        Depends(get_sheet_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing sheet.

    :param sheet_id: id of the sheet.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    service.replace_sheet(sheet_replace_from_dto(sheet_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/sheets/{sheet_id}", status_code=204, response_class=Response)
def delete_sheet(
    sheet_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SheetCatalog, Depends(get_sheet_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a sheet.

    :param sheet_id: id of the sheet.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_sheet(SheetID(sheet_id))
    session.commit()
    return Response(status_code=204)

@router.get("/staples", response_model=list[StapleReadDto])
def list_staples(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> list[StapleReadDto]:
    return [staple_to_read_dto(row) for row in service.staples()]


@router.get("/staples/{staple_id}", response_model=StapleReadDto)
def get_staple(
    staple_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
) -> StapleReadDto:
    return staple_to_read_dto(service.staple(StapleID(staple_id)))


@router.post("/staples", response_model=CreatedIdDto)
def create_staple(
    body: StapleWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    name, price = staple_from_write_dto(body)
    new_id = service.create_staple(name, price)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/staples/{staple_id}", status_code=204, response_class=Response)
def replace_staple(
    staple_id: int,
    body: StapleWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[StapleCatalog, Session],
        Depends(get_staple_catalog_and_session),
    ],
) -> Response:
    service, session = deps
    service.replace_staple(staple_replace_from_dto(staple_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/staples/{staple_id}", status_code=204, response_class=Response)
def delete_staple(
    staple_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleCatalog, Depends(get_staple_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    service.delete_staple(StapleID(staple_id))
    session.commit()
    return Response(status_code=204)


@router.get("/glues", response_model=list[GlueReadDto])
def list_glues(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> list[GlueReadDto]:
    return [glue_to_read_dto(row) for row in service.glues()]


@router.get("/glues/{glue_id}", response_model=GlueReadDto)
def get_glue(
    glue_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
) -> GlueReadDto:
    return glue_to_read_dto(service.glue(GlueID(glue_id)))


@router.post("/glues", response_model=CreatedIdDto)
def create_glue(
    body: GlueWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    name, price = glue_from_write_dto(body)
    new_id = service.create_glue(name, price)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/glues/{glue_id}", status_code=204, response_class=Response)
def replace_glue(
    glue_id: int,
    body: GlueWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[GlueCatalog, Session],
        Depends(get_glue_catalog_and_session),
    ],
) -> Response:
    service, session = deps
    service.replace_glue(glue_replace_from_dto(glue_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/glues/{glue_id}", status_code=204, response_class=Response)
def delete_glue(
    glue_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueCatalog, Depends(get_glue_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    service.delete_glue(GlueID(glue_id))
    session.commit()
    return Response(status_code=204)
