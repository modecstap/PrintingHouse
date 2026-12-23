"""Edges catalog HTTP API."""

from backend.server.edges.dto import EdgesDto
from backend.server.edges.mapping import edges_from_dto, edges_to_dto
from backend.server.edges.routes import router

__all__ = ["EdgesDto", "edges_from_dto", "edges_to_dto", "router"]