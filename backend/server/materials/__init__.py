"""Materials catalog HTTP API."""

from backend.server.materials.dto import PaperDto
from backend.server.materials.mapping import paper_from_dto, paper_to_dto
from backend.server.materials.routes import router

__all__ = [
    "router",
    "PaperDto",
    "paper_from_dto",
    "paper_to_dto",
]