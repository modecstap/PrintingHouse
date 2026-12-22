"""Protected staff catalog HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend.new_core.personal.cutter_operator import CutterOperatorCatalog
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorCatalog
from backend.new_core.personal.laminator_operator import LaminatorOperatorCatalog

from backend.new_core.personal.glue_operator import GlueOperatorCatalog, GlueOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorCatalog, SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorCatalog, StapleOperatorID
from backend.new_core.personal.press_operator import PressOperatorCatalog
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import PressOperatorID
from backend.server.catalog_mapping import (
    cutter_operator_replace_from_dto,
    die_cut_operator_replace_from_dto,
    laminator_operator_replace_from_dto,
    operator_from_write_dto,
    operator_to_dto,

    glue_operator_replace_from_dto,
    spiral_operator_replace_from_dto,
    staple_operator_replace_from_dto,
    press_operator_replace_from_dto,
)
from backend.server.dependencies import (
    get_cutter_operator_catalog,
    get_cutter_operator_catalog_and_session,
    get_db_session,
    get_die_cut_operator_catalog,
    get_die_cut_operator_catalog_and_session,
    get_laminator_operator_catalog,
    get_laminator_operator_catalog_and_session,
    get_press_operator_catalog,

    get_glue_operator_catalog,
    get_glue_operator_catalog_and_session,
    get_spiral_operator_catalog,
    get_spiral_operator_catalog_and_session,
    get_staple_operator_catalog,
    get_staple_operator_catalog_and_session,
    get_press_operator_catalog_and_session,
    require_engineer,
    require_sales_or_engineer,
)
from backend.server.schemas import CreatedIdDto, OperatorDto, OperatorWriteDto

__all__ = [
    "list_press_operators",
    "get_press_operator",
    "create_press_operator",
    "replace_press_operator",
    "delete_press_operator",
    "list_laminator_operators",
    "get_laminator_operator",
    "create_laminator_operator",
    "replace_laminator_operator",
    "delete_laminator_operator",
    "list_cutter_operators",
    "get_cutter_operator",
    "create_cutter_operator",
    "replace_cutter_operator",
    "delete_cutter_operator",
    "list_die_cut_operators",
    "get_die_cut_operator",
    "create_die_cut_operator",
    "replace_die_cut_operator",
    "delete_die_cut_operator",
]

router = APIRouter(prefix="/api/staff", tags=["staff"])


def _require_body_id_matches_path(path_id: int, body_id: int) -> None:
    """Handles require body id matches path.

    :param path_id: id of the path.
    :param body_id: id of the body.

    :raises HTTPException: when the operation fails.
    """
    if body_id != path_id:
        raise HTTPException(
            status_code=400,
            detail="id в теле запроса должен совпадать с id в пути",
        )


@router.get("/press-operators", response_model=list[OperatorDto])
def list_press_operators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        PressOperatorCatalog,
        Depends(get_press_operator_catalog),
    ],
) -> list[OperatorDto]:
    """Returns every press operator.

    :param service: the service.

    :return: the list[OperatorDto] result.
    """
    return [operator_to_dto(row) for row in service.press_operators()]


@router.get("/press-operators/{operator_id}", response_model=OperatorDto)
def get_press_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        PressOperatorCatalog,
        Depends(get_press_operator_catalog),
    ],
) -> OperatorDto:
    """Returns one press operator by id.

    :param operator_id: id of the operator.
    :param service: the service.

    :return: the OperatorDto result.
    """
    return operator_to_dto(service.press_operator(PressOperatorID(operator_id)))


@router.post("/press-operators", response_model=CreatedIdDto)
def create_press_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        PressOperatorCatalog,
        Depends(get_press_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new press operator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, salary = operator_from_write_dto(body)
    new_id = service.create_press_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/press-operators/{operator_id}",
            status_code=204, response_class=Response)
def replace_press_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[PressOperatorCatalog, Session],
        Depends(get_press_operator_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing press operator.

    :param operator_id: id of the operator.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_press_operator(
        press_operator_replace_from_dto(
            operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/press-operators/{operator_id}",
               status_code=204, response_class=Response)
def delete_press_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        PressOperatorCatalog,
        Depends(get_press_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a press operator.

    :param operator_id: id of the operator.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_press_operator(PressOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)


@router.get("/laminator-operators", response_model=list[OperatorDto])
def list_laminator_operators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        LaminatorOperatorCatalog,
        Depends(get_laminator_operator_catalog),
    ],
) -> list[OperatorDto]:
    """Returns every laminator operator.

    :param service: the service.

    :return: the list[OperatorDto] result.
    """
    return [operator_to_dto(row) for row in service.laminator_operators()]


@router.get("/laminator-operators/{operator_id}", response_model=OperatorDto)
def get_laminator_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        LaminatorOperatorCatalog,
        Depends(get_laminator_operator_catalog),
    ],
) -> OperatorDto:
    """Returns one laminator operator by id.

    :param operator_id: id of the operator.
    :param service: the service.

    :return: the OperatorDto result.
    """
    return operator_to_dto(
        service.laminator_operator(LaminatorOperatorID(operator_id)),
    )


@router.post("/laminator-operators", response_model=CreatedIdDto)
def create_laminator_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        LaminatorOperatorCatalog,
        Depends(get_laminator_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new laminator operator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, salary = operator_from_write_dto(body)
    new_id = service.create_laminator_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put(
    "/laminator-operators/{operator_id}",
    status_code=204,
    response_class=Response,
)
def replace_laminator_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[LaminatorOperatorCatalog, Session],
        Depends(get_laminator_operator_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing laminator operator.

    :param operator_id: id of the operator.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_laminator_operator(
        laminator_operator_replace_from_dto(operator_id, body),
    )
    session.commit()
    return Response(status_code=204)


@router.delete(
    "/laminator-operators/{operator_id}",
    status_code=204,
    response_class=Response,
)
def delete_laminator_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        LaminatorOperatorCatalog,
        Depends(get_laminator_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a laminator operator.

    :param operator_id: id of the operator.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_laminator_operator(LaminatorOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)


@router.get("/cutter-operators", response_model=list[OperatorDto])
def list_cutter_operators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> list[OperatorDto]:
    """Returns every cutter operator.

    :param service: the service.

    :return: the list[OperatorDto] result.
    """
    return [operator_to_dto(row) for row in service.cutter_operators()]


@router.get("/cutter-operators/{operator_id}", response_model=OperatorDto)
def get_cutter_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
) -> OperatorDto:
    """Returns one cutter operator by id.

    :param operator_id: id of the operator.
    :param service: the service.

    :return: the OperatorDto result.
    """
    return operator_to_dto(
        service.cutter_operator(
            CutterOperatorID(operator_id)))


@router.post("/cutter-operators", response_model=CreatedIdDto)
def create_cutter_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new cutter operator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, salary = operator_from_write_dto(body)
    new_id = service.create_cutter_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/cutter-operators/{operator_id}",
            status_code=204, response_class=Response)
def replace_cutter_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[CutterOperatorCatalog, Session],
        Depends(get_cutter_operator_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing cutter operator.

    :param operator_id: id of the operator.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_cutter_operator(
        cutter_operator_replace_from_dto(
            operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/cutter-operators/{operator_id}",
               status_code=204, response_class=Response)
def delete_cutter_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        CutterOperatorCatalog,
        Depends(get_cutter_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a cutter operator.

    :param operator_id: id of the operator.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_cutter_operator(CutterOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)


@router.get("/die-cut-operators", response_model=list[OperatorDto])
def list_die_cut_operators(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        DieCutterOperatorCatalog,
        Depends(get_die_cut_operator_catalog),
    ],
) -> list[OperatorDto]:
    """Returns every die-cut operator.

    :param service: the service.

    :return: the list[OperatorDto] result.
    """
    return [operator_to_dto(row) for row in service.die_cut_operators()]


@router.get("/die-cut-operators/{operator_id}", response_model=OperatorDto)
def get_die_cut_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[
        DieCutterOperatorCatalog,
        Depends(get_die_cut_operator_catalog),
    ],
) -> OperatorDto:
    """Returns one die-cut operator by id.

    :param operator_id: id of the operator.
    :param service: the service.

    :return: the OperatorDto result.
    """
    return operator_to_dto(
        service.die_cut_operator(DieCutterOperatorID(operator_id)),
    )


@router.post("/die-cut-operators", response_model=CreatedIdDto)
def create_die_cut_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        DieCutterOperatorCatalog,
        Depends(get_die_cut_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    """Inserts a new die-cut operator and returns its assigned id.

    :param body: request body payload.
    :param service: the service.
    :param session: database session.

    :return: the CreatedIdDto result.
    """
    name, salary = operator_from_write_dto(body)
    new_id = service.create_die_cut_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put(
    "/die-cut-operators/{operator_id}",
    status_code=204,
    response_class=Response,
)
def replace_die_cut_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[DieCutterOperatorCatalog, Session],
        Depends(get_die_cut_operator_catalog_and_session),
    ],
) -> Response:
    """Replaces non-id fields of an existing die-cut operator.

    :param operator_id: id of the operator.
    :param body: request body payload.
    :param deps: the deps.

    :return: the Response result.
    """
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_die_cut_operator(
        die_cut_operator_replace_from_dto(
            operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete(
    "/die-cut-operators/{operator_id}",
    status_code=204,
    response_class=Response,
)
def delete_die_cut_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[
        DieCutterOperatorCatalog,
        Depends(get_die_cut_operator_catalog),
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Removes a die-cut operator.

    :param operator_id: id of the operator.
    :param service: the service.
    :param session: database session.

    :return: the Response result.
    """
    service.delete_die_cut_operator(DieCutterOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)

@router.get("/staple-operators", response_model=list[OperatorDto])
def list_staple_operator(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> list[OperatorDto]:
    return [operator_to_dto(row) for row in service.staple_operators()]


@router.get("/staple-operators/{operator_id}", response_model=OperatorDto)
def get_staple_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
) -> OperatorDto:
    return operator_to_dto(service.staple_operator(StapleOperatorID(operator_id)))


@router.post("/staple-operators", response_model=CreatedIdDto)
def create_staple_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    name, salary = operator_from_write_dto(body)
    new_id = service.create_staple_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/staple-operators/{operator_id}", status_code=204, response_class=Response)
def replace_staple_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[StapleOperatorCatalog, Session],
        Depends(get_staple_operator_catalog_and_session),
    ],
) -> Response:
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_staple_operator(staple_operator_replace_from_dto(operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/staple-operators/{operator_id}", status_code=204, response_class=Response)
def delete_staple_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[StapleOperatorCatalog, Depends(get_staple_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    service.delete_staple_operator(StapleOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)

@router.get("/glue-operators", response_model=list[OperatorDto])
def list_glue_operator(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueOperatorCatalog, Depends(get_glue_operator_catalog)],
) -> list[OperatorDto]:
    return [operator_to_dto(row) for row in service.glue_operators()]


@router.get("/glue-operators/{operator_id}", response_model=OperatorDto)
def get_glue_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[GlueOperatorCatalog, Depends(get_glue_operator_catalog)],
) -> OperatorDto:
    return operator_to_dto(service.glue_operator(GlueOperatorID(operator_id)))


@router.post("/glue-operators", response_model=CreatedIdDto)
def create_glue_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueOperatorCatalog, Depends(get_glue_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    name, salary = operator_from_write_dto(body)
    new_id = service.create_glue_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/glue-operators/{operator_id}", status_code=204, response_class=Response)
def replace_glue_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[GlueOperatorCatalog, Session],
        Depends(get_glue_operator_catalog_and_session),
    ],
) -> Response:
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_glue_operator(glue_operator_replace_from_dto(operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/glue-operators/{operator_id}", status_code=204, response_class=Response)
def delete_glue_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[GlueOperatorCatalog, Depends(get_glue_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    service.delete_glue_operator(GlueOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)

@router.get("/spiral-operators", response_model=list[OperatorDto])
def list_spiral_operator(
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpiralOperatorCatalog, Depends(get_spiral_operator_catalog)],
) -> list[OperatorDto]:
    return [operator_to_dto(row) for row in service.spiral_operators()]


@router.get("/spiral-operators/{operator_id}", response_model=OperatorDto)
def get_spiral_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_sales_or_engineer)],
    service: Annotated[SpiralOperatorCatalog, Depends(get_spiral_operator_catalog)],
) -> OperatorDto:
    return operator_to_dto(service.spiral_operator(SpiralOperatorID(operator_id)))


@router.post("/spiral-operators", response_model=CreatedIdDto)
def create_spiral_operator(
    body: OperatorWriteDto,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpiralOperatorCatalog, Depends(get_spiral_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> CreatedIdDto:
    name, salary = operator_from_write_dto(body)
    new_id = service.create_spiral_operator(name, salary)
    session.commit()
    return CreatedIdDto(id=new_id.value)


@router.put("/spiral-operators/{operator_id}", status_code=204, response_class=Response)
def replace_spiral_operator(
    operator_id: int,
    body: OperatorDto,
    _user: Annotated[str, Depends(require_engineer)],
    deps: Annotated[
        tuple[SpiralOperatorCatalog, Session],
        Depends(get_spiral_operator_catalog_and_session),
    ],
) -> Response:
    service, session = deps
    _require_body_id_matches_path(operator_id, body.id)
    service.replace_spiral_operator(spiral_operator_replace_from_dto(operator_id, body))
    session.commit()
    return Response(status_code=204)


@router.delete("/spiral-operators/{operator_id}", status_code=204, response_class=Response)
def delete_spiral_operator(
    operator_id: int,
    _user: Annotated[str, Depends(require_engineer)],
    service: Annotated[SpiralOperatorCatalog, Depends(get_spiral_operator_catalog)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    service.delete_spiral_operator(SpiralOperatorID(operator_id))
    session.commit()
    return Response(status_code=204)
