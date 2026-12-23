"""Equipment catalog HTTP API."""

from fastapi import APIRouter

from backend.server.equipment.cutter.routes import router as cutter_router
from backend.server.equipment.glue_binder.routes import router as glue_binder_router
from backend.server.equipment.laminator.routes import router as laminator_router
from backend.server.equipment.printer.routes import router as printer_router
from backend.server.equipment.spiral_binder.routes import router as spiral_binder_router
from backend.server.equipment.staple_binder.routes import router as staple_binder_router

router = APIRouter(prefix="/api/equipment", tags=["equipment"])
router.include_router(printer_router)
router.include_router(laminator_router)
router.include_router(cutter_router)
router.include_router(staple_binder_router)
router.include_router(glue_binder_router)
router.include_router(spiral_binder_router)

__all__ = ["router"]