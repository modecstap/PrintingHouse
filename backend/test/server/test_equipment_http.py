"""Equipment catalog routes with a fake :class:`PrinterCatalog`."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from fastapi.testclient import TestClient

from backend.auth.config import AuthConfig
from backend.auth.passwords import hash_password
from backend.auth.tokens import create_access_token
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.materials.film import LaminateKind
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.equipment.printer import PrinterNotFound
from backend.new_core.values.money import Money
from backend.server import dependencies
from backend.server.app import create_app
from backend.test.server.conftest import InMemoryUserStore, _DummyDatabase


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

@dataclass
class _FakePrinterCatalog:
    """Fake Printer Catalog.
    """
    printers_rows: tuple[Printer, ...] = ()
    missing_printer_ids: set[int] = field(default_factory=set)
    calls: list[str] = field(default_factory=list)
    last_replace_printer: Printer | None = None

    def printers(self) -> tuple[Printer, ...]:
        """Handles printers.

        :return: the tuple[Printer, ...] result.
        """
        self.calls.append("list")
        return self.printers_rows

    def printer(self, printer_id: PrinterID) -> Printer:
        """Handles printer.

        :param printer_id: id of the printer.

        :return: the Printer result.
        """
        self.calls.append(f"get:{printer_id.value}")
        return self.printers_rows[0]

    def save_printer(self, printer: Printer) -> None:
        """Persists the printer.

        :param printer: the printer.
        """
        self.calls.append(f"save:{printer.id.value}")

    def create_printer(
        self,
        name: str,
        prices,
    ) -> PrinterID:
        """Creates a printer.

        :param name: the name.
        :param prices: the prices.

        :return: the PrinterID result.
        """
        self.calls.append("create_printer")
        return PrinterID(7)

    def replace_printer(self, printer: Printer) -> None:
        """Replaces the printer.

        :param printer: the printer.

        :raises PrinterNotFound: when the operation fails.
        """
        if printer.id.value in self.missing_printer_ids:
            raise PrinterNotFound("replace", printer.id)
        self.calls.append(f"replace:{printer.id.value}")
        self.last_replace_printer = printer

    def delete_printer(self, printer_id: PrinterID) -> None:
        """Deletes the printer.

        :param printer_id: id of the printer.
        """
        self.calls.append(f"delete:{printer_id.value}")


_AUTH = AuthConfig("unit-test-secret", "HS256", 60)


def _client_with_fake(
        fake: _FakePrinterCatalog) -> tuple[TestClient, dict[str, str]]:
    """Handles client with fake.

    :param fake: the fake.

    :return: the tuple[TestClient, dict[str, str]] result.
    """
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_printer_catalog] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_equipment_routes_require_token():
    """Handles test equipment routes require token.
    """
    fake = _FakePrinterCatalog()
    client, _ = _client_with_fake(fake)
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
    fake = _FakePrinterCatalog()
    client, headers = _client_with_fake(fake)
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
    fake = _FakePrinterCatalog()
    client, headers = _client_with_fake(fake)
    response = client.put(
        "/api/equipment/printers/5",
        headers=headers,
        json=_PRINTER_JSON,
    )
    assert response.status_code == 204
    assert fake.calls == ["replace:5"]
    assert fake.last_replace_printer == Printer(
        id=PrinterID(5),
        name="Тест",
        prices=PrinterPrices(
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
    fake = _FakePrinterCatalog()
    client, headers = _client_with_fake(fake)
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
    fake = _FakePrinterCatalog(missing_printer_ids={9})
    client, headers = _client_with_fake(fake)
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
    fake = _FakePrinterCatalog()
    client, _ = _client_with_fake(fake)
    assert client.put(
        "/api/equipment/printers/5",
        json=_PRINTER_JSON).status_code == 401


@dataclass
class _FakeStapleBinderCatalog:
    """Fake staple binder catalog for HTTP tests."""

    calls: list[str] = field(default_factory=list)

    def staple_binders(self) -> tuple:
        return ()

    def create_staple_binder(self, name: str, startup: Money) -> StapleBinderID:
        self.calls.append("create_staple_binder")
        return StapleBinderID(8)


def test_create_staple_binder_returns_id() -> None:
    """POST /api/equipment/staple-binders returns the assigned id."""
    fake = _FakeStapleBinderCatalog()
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_staple_binder_catalog] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    client = TestClient(app)
    response = client.post(
        "/api/equipment/staple-binders",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "СШ-1", "startup": "10.00"},
    )
    assert response.status_code == 200
    assert response.json() == {"id": 8}
    assert fake.calls == ["create_staple_binder"]


@dataclass
class _FakeLaminatorCatalog:
    """Fake laminator catalog for HTTP tests."""

    laminators_rows: tuple[Laminator, ...] = ()
    calls: list[str] = field(default_factory=list)
    created_laminator_id: int = 4
    last_create_laminator: tuple[str, Money, LaminateKind] | None = None
    last_replace_laminator: Laminator | None = None

    def laminators(self) -> tuple[Laminator, ...]:
        self.calls.append("list_laminators")
        return self.laminators_rows

    def laminator(self, laminator_id: LaminatorID) -> Laminator:
        self.calls.append(f"get_laminator:{laminator_id.value}")
        return self.laminators_rows[0]

    def create_laminator(
        self,
        name: str,
        startup: Money,
        kind: LaminateKind,
    ) -> LaminatorID:
        self.calls.append("create_laminator")
        self.last_create_laminator = (name, startup, kind)
        return LaminatorID(self.created_laminator_id)

    def replace_laminator(self, laminator: Laminator) -> None:
        self.calls.append(f"replace:{laminator.id.value}")
        self.last_replace_laminator = laminator


def _client_with_laminator_fake(
    fake: _FakeLaminatorCatalog,
) -> tuple[TestClient, dict[str, str]]:
    store = InMemoryUserStore({"tester": hash_password("pass")})
    app = create_app(_AUTH, _DummyDatabase())
    app.dependency_overrides[dependencies.get_laminator_catalog] = lambda: fake
    app.dependency_overrides[dependencies.get_user_store] = lambda: store
    app.dependency_overrides[dependencies.get_auth_config] = lambda: _AUTH
    token = create_access_token("tester", _AUTH)
    headers = {"Authorization": f"Bearer {token}"}
    return TestClient(app), headers


def test_create_laminator_forwards_kind():
    """POST laminator passes kind to the catalog."""
    fake = _FakeLaminatorCatalog(created_laminator_id=9)
    client, headers = _client_with_laminator_fake(fake)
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
    fake = _FakeLaminatorCatalog()
    client, headers = _client_with_laminator_fake(fake)
    response = client.put(
        "/api/equipment/laminators/3",
        headers=headers,
        json={"id": 3, "name": "L-1", "startup": "10", "kind": "ROLL"},
    )
    assert response.status_code == 204
    assert fake.last_replace_laminator == Laminator(
        id=LaminatorID(3),
        name="L-1",
        startup=Money(Decimal("10")),
        kind=LaminateKind.ROLL,
    )


def test_get_laminator_includes_kind():
    """GET laminator returns kind in the JSON body."""
    fake = _FakeLaminatorCatalog(
        laminators_rows=(
            Laminator(
                id=LaminatorID(2),
                name="pkt",
                startup=Money(Decimal("5")),
                kind=LaminateKind.PACKET,
            ),
        ),
    )
    client, headers = _client_with_laminator_fake(fake)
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
    fake = _FakeLaminatorCatalog()
    client, headers = _client_with_laminator_fake(fake)
    response = client.post(
        "/api/equipment/laminators",
        headers=headers,
        json={"name": "L", "startup": "1"},
    )
    assert response.status_code == 422
    assert fake.calls == []
