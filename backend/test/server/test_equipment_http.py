"""Equipment catalog routes with a fake :class:`PrinterCatalog`."""

from __future__ import annotations

from decimal import Decimal

from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.printer import PrinterID, PrinterPrices
from backend.new_core.materials.film import LaminateKind
from backend.new_core.values.money import Money
from backend.server import dependencies
from backend.test.server.catalog_http import (
    FakeLaminatorCatalog,
    FakePrinterCatalog,
    FakeStapleBinderCatalog,
    catalog_http_client,
)

__all__ = [
    "test_equipment_routes_require_token",
    "test_create_printer_returns_id",
    "test_create_staple_binder_returns_id",
    "test_replace_printer_204",
    "test_replace_printer_400_when_body_id_differs",
    "test_replace_printer_404_when_missing",
    "test_replace_printer_requires_token",
    "test_create_laminator_forwards_kind",
    "test_replace_laminator_includes_kind",
    "test_get_laminator_includes_kind",
    "test_create_laminator_without_kind_422",
]


def _client_with_printer_fake(
    fake: FakePrinterCatalog,
) -> tuple:
    return catalog_http_client({dependencies.get_printer_catalog: lambda: fake})


def _client_with_laminator_fake(fake: FakeLaminatorCatalog) -> tuple:
    return catalog_http_client({dependencies.get_laminator_catalog: lambda: fake})


def test_equipment_routes_require_token():
    """Handles test equipment routes require token.
    """
    fake = FakePrinterCatalog()
    with _client_with_printer_fake(fake) as (client, _):
        assert client.get("/api/equipment/printers").status_code == 401


_PRINTER_WRITE_JSON = {
    "name": "Тест",
    "startup": "0",
    "cyan": "0",
    "magenta": "0",
    "yellow": "0",
    "black": "0",
}


def test_create_printer_returns_id():
    """Handles test create printer returns id.
    """
    fake = FakePrinterCatalog()
    with _client_with_printer_fake(fake) as (client, headers):
        response = client.post(
            "/api/equipment/printers",
            headers=headers,
            json=_PRINTER_WRITE_JSON,
        )
        assert response.status_code == 200
        assert response.json() == {"id": 7}
        assert fake.calls == ["create_printer"]


_PRINTER_JSON = {
    "id": 5,
    "name": "Тест",
    "startup": "0",
    "cyan": "0",
    "magenta": "0",
    "yellow": "0",
    "black": "0",
}


def test_replace_printer_204():
    """Handles test replace printer 204.
    """
    fake = FakePrinterCatalog()
    with _client_with_printer_fake(fake) as (client, headers):
        response = client.put(
            "/api/equipment/printers/5",
            headers=headers,
            json=_PRINTER_JSON,
        )
        assert response.status_code == 204
        assert fake.calls == ["replace:5"]
        assert fake.last_replace_printer == (
            PrinterID(5),
            "Тест",
            PrinterPrices(
                startup=Money(Decimal("0")),
                cyan=Money(Decimal("0")),
                magenta=Money(Decimal("0")),
                yellow=Money(Decimal("0")),
                black=Money(Decimal("0")),
            ),
        )


def test_replace_printer_400_when_body_id_differs():
    """Handles test replace printer 400 when body id differs.
    """
    fake = FakePrinterCatalog()
    with _client_with_printer_fake(fake) as (client, headers):
        body = dict(_PRINTER_JSON, id=6)
        response = client.put(
            "/api/equipment/printers/5",
            headers=headers,
            json=body,
        )
        assert response.status_code == 400
        assert fake.calls == []


def test_replace_printer_404_when_missing():
    """Handles test replace printer 404 when missing.
    """
    fake = FakePrinterCatalog(missing_printer_ids={9})
    with _client_with_printer_fake(fake) as (client, headers):
        body = dict(_PRINTER_JSON, id=9)
        response = client.put(
            "/api/equipment/printers/9",
            headers=headers,
            json=body,
        )
        assert response.status_code == 404


def test_replace_printer_requires_token():
    """Handles test replace printer requires token.
    """
    fake = FakePrinterCatalog()
    with _client_with_printer_fake(fake) as (client, _):
        assert client.put(
            "/api/equipment/printers/5",
            json=_PRINTER_JSON).status_code == 401


def test_create_staple_binder_returns_id() -> None:
    """POST /api/equipment/staple-binders returns the assigned id."""
    fake = FakeStapleBinderCatalog()
    with catalog_http_client(
        {dependencies.get_staple_binder_catalog: lambda: fake},
    ) as (client, headers):
        response = client.post(
            "/api/equipment/staple-binders",
            headers=headers,
            json={"name": "СШ-1", "startup": "10.00"},
        )
        assert response.status_code == 200
        assert response.json() == {"id": 8}
        assert fake.calls == ["create_staple_binder"]


def test_create_laminator_forwards_kind():
    """POST laminator passes kind to the catalog."""
    fake = FakeLaminatorCatalog(created_laminator_id=9)
    with _client_with_laminator_fake(fake) as (client, headers):
        response = client.post(
            "/api/equipment/laminators",
            headers=headers,
            json={"name": "pack unit", "startup": "50", "kind": "PACKET"},
        )
        assert response.status_code == 200
        assert response.json() == {"id": 9}
        assert fake.last_create_laminator == (
            "pack unit",
            Money(Decimal("50")),
            LaminateKind.PACKET,
        )


def test_replace_laminator_includes_kind():
    """PUT laminator maps kind into the domain entity."""
    fake = FakeLaminatorCatalog()
    with _client_with_laminator_fake(fake) as (client, headers):
        response = client.put(
            "/api/equipment/laminators/3",
            headers=headers,
            json={"id": 3, "name": "L-1", "startup": "10", "kind": "ROLL"},
        )
        assert response.status_code == 204
        assert fake.last_replace_laminator == (
            LaminatorID(3),
            "L-1",
            Money(Decimal("10")),
            LaminateKind.ROLL,
        )


def test_get_laminator_includes_kind():
    """GET laminator returns kind in the JSON body."""
    fake = FakeLaminatorCatalog(
        laminators_rows=(
            Laminator(
                id=LaminatorID(2),
                name="pkt",
                startup=Money(Decimal("5")),
                kind=LaminateKind.PACKET,
            ),
        ),
    )
    with _client_with_laminator_fake(fake) as (client, headers):
        response = client.get("/api/equipment/laminators/2", headers=headers)
        assert response.status_code == 200
        assert response.json() == {
            "id": 2,
            "name": "pkt",
            "startup": "5.00",
            "kind": "PACKET",
        }


def test_create_laminator_without_kind_422():
    """Laminator create requires kind."""
    fake = FakeLaminatorCatalog()
    with _client_with_laminator_fake(fake) as (client, headers):
        response = client.post(
            "/api/equipment/laminators",
            headers=headers,
            json={"name": "L", "startup": "1"},
        )
        assert response.status_code == 422
        assert fake.calls == []
