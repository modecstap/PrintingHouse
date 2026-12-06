"""LaminatorCatalog application service."""

from decimal import Decimal

from backend.new_core.equipment.laminator import LaminatorCatalog, LaminatorFactory
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import InMemoryLaminatorRepository


def test_create_laminator_stores_kind():
    laminators = InMemoryLaminatorRepository()
    catalog = LaminatorCatalog(laminators, LaminatorFactory(laminators))

    laminator_id = catalog.create_laminator(
        "packet",
        Money(Decimal("15")),
        LaminateKind.PACKET,
    )

    stored = catalog.laminator(laminator_id)
    assert stored.kind is LaminateKind.PACKET