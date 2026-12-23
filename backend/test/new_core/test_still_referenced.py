"""StillReferenced hierarchy vs CatalogIdOccupied."""

from __future__ import annotations

from backend.new_core.coating import Coating
from backend.new_core.coating.repository import CoatingAlreadyExists, CoatingInUse
from backend.new_core.errors import CatalogIdOccupied, StillReferenced
from backend.new_core.order import OrderReferenced
from backend.new_core.order.order import OrderID

__all__ = [
    "test_coating_in_use_is_still_referenced_not_catalog_id_occupied",
    "test_order_referenced_is_still_referenced",
    "test_coating_already_exists_is_catalog_id_occupied_not_still_referenced",
]


def test_coating_in_use_is_still_referenced_not_catalog_id_occupied() -> None:
    """CoatingInUse maps to StillReferenced, not duplicate-id errors."""
    exc = CoatingInUse(Coating("Матовая"))
    assert isinstance(exc, StillReferenced)
    assert not isinstance(exc, CatalogIdOccupied)


def test_order_referenced_is_still_referenced() -> None:
    """OrderReferenced is a StillReferenced conflict."""
    exc = OrderReferenced(OrderID(7))
    assert isinstance(exc, StillReferenced)


def test_coating_already_exists_is_catalog_id_occupied_not_still_referenced() -> None:
    """Duplicate coating names stay under CatalogIdOccupied."""
    exc = CoatingAlreadyExists(Coating("Матовая"))
    assert isinstance(exc, CatalogIdOccupied)
    assert not isinstance(exc, StillReferenced)