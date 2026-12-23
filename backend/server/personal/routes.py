"""Staff catalog area router."""

from fastapi import APIRouter

from backend.server.personal.cutter_operator.routes import router as cutter_operator_router
from backend.server.personal.die_cutter_operator.routes import (
    router as die_cutter_operator_router,
)
from backend.server.personal.glue_operator.routes import router as glue_operator_router
from backend.server.personal.laminator_operator.routes import (
    router as laminator_operator_router,
)
from backend.server.personal.press_operator.routes import router as press_operator_router
from backend.server.personal.spiral_operator.routes import router as spiral_operator_router
from backend.server.personal.staple_operator.routes import router as staple_operator_router

router = APIRouter(prefix="/api/staff", tags=["staff"])
router.include_router(press_operator_router)
router.include_router(laminator_operator_router)
router.include_router(cutter_operator_router)
router.include_router(die_cutter_operator_router)
router.include_router(staple_operator_router)
router.include_router(glue_operator_router)
router.include_router(spiral_operator_router)