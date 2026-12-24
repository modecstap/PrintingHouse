"""Order routes with a fake :class:`OrderService`."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from backend.new_core.pricing import OrderReport
from backend.new_core.order import OrderIdOccupied
from backend.new_core.errors import CatalogNotFound
from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.product import BindingSide, Product, SpiralBinding, StapleBinding
from backend.new_core.order.order import Order, OrderContent, OrderID
from backend.new_core.order import OrderReferenced
from backend.new_core.order.repository import OrderNotFound
from backend.new_core.values.money import Money
from backend.new_core.values.percent import Percent
from backend.server import dependencies
from backend.test.new_core.in_memory_repositories import InMemorySheetRepository
from backend.test.new_core.test_print_run import build_worked_run
from backend.test.server.http_client import authenticated_client
from backend.test.storage.helpers import (
    content_from_run,
    make_order,
    product_from_run,
)


__all__ = [
    "test_orders_missing_token_401",
    "test_quote_200_and_save_not_called",
    "test_save_returns_id",
    "test_save_passes_description_to_service",
    "test_get_order_404",
    "test_list_limit_query",
    "test_bad_product_422",
    "test_save_409_on_allocation_failure",
    "test_quote_404_on_key_error",
    "test_replace_returns_same_id",
    "test_replace_404_when_missing",
    "test_unknown_binding_type_is_422_and_does_not_save",
    "test_unknown_binding_side_is_422_and_does_not_save",
    "test_negative_binding_price_is_422_and_does_not_save",
    "test_get_and_list_return_binding",
    "test_get_and_list_return_spiral_binding",
    "test_staple_missing_staple_id_is_422_and_does_not_save",
    "test_staple_count_zero_is_422_and_does_not_save",
    "test_spiral_count_zero_is_422_and_does_not_save",
    "test_spiral_missing_spring_count_is_422_and_does_not_save",
    "test_duplicate_page_spec_quote_is_422_and_does_not_save",
    "test_duplicate_page_spec_save_is_422_and_does_not_save",
    "test_duplicate_page_spec_replace_is_422_and_does_not_replace",
    "test_save_and_replace_invoke_order_service",
    "test_quote_list_get_and_report_do_not_save_or_replace",
    "test_get_order_blocks_include_press_sheet_id",
    "test_legacy_press_sheet_without_id_is_422",
    "test_delete_order_204",
    "test_delete_order_409_when_referenced",
    "test_delete_order_404_when_missing",
    "test_delete_order_missing_token_401",
]

@dataclass
class _FakeOrderService:
    """Fake Order Service.
    """
    calls: list[str] = field(default_factory=list)
    quote_report: OrderReport | None = None
    save_id: OrderID = OrderID(9)
    orders: tuple[Order, ...] = ()
    quote_error: Exception | None = None
    save_error: Exception | None = None
    replace_error: Exception | None = None
    get_error: Exception | None = None
    delete_error: Exception | None = None

    def get_orders(self, limit: int) -> tuple[Order, ...]:
        """Returns the orders.

        :param limit: the limit.

        :return: the tuple[Order, ...] result.
        """
        self.calls.append(f"list:{limit}")
        return self.orders[:limit]

    def get_order(self, order_id: OrderID) -> Order:
        """Returns the order.

        :param order_id: id of the order.

        :raises OrderNotFound: when the operation fails.

        :return: the Order result.
        """
        self.calls.append(f"get:{order_id.value}")
        if self.get_error:
            raise self.get_error
        for order in self.orders:
            if order.id == order_id:
                return order
        raise OrderNotFound("take", order_id)

    def order_report(self, order_id: OrderID) -> OrderReport:
        """Handles order report.

        :param order_id: id of the order.

        :return: the OrderReport result.
        """
        self.calls.append(f"report:{order_id.value}")
        return self.quote_report or OrderReport(
            product_price=Money(Decimal("1")),
            order_price=Money(Decimal("2")),
            income=Money(Decimal("1")),
            impositions=(1,),
        )

    def quote(self, product, productions, count: int) -> OrderReport:
        """Handles quote.

        :param product: the product.
        :param productions: the productions.
        :param count: the count.

        :return: the OrderReport result.
        """
        self.calls.append(f"quote:{count}")
        if self.quote_error:
            raise self.quote_error
        return self.quote_report or OrderReport(
            product_price=Money(Decimal("3")),
            order_price=Money(Decimal("4")),
            income=Money(Decimal("1")),
            impositions=(2,),
        )

    def save(
            self,
            product,
            productions,
            count: int,
            description: str = "",
    ) -> OrderID:
        """Persists the save.

        :param product: the product.
        :param productions: the productions.
        :param count: the count.
        :param description: the description.

        :return: the OrderID result.
        """
        self.calls.append(f"save:{count}:{description}")
        if self.save_error:
            raise self.save_error
        return self.save_id

    def replace(
        self,
        order_id: OrderID,
        content: OrderContent,
    ) -> OrderID:
        """Replaces the replace.

        :param order_id: id of the order.
        :param content: the content.

        :return: the OrderID result.
        """
        self.calls.append(
            f"replace:{order_id.value}:{content.count}:{content.description}",
        )
        if self.replace_error:
            raise self.replace_error
        return order_id

    def delete(self, order_id: OrderID) -> None:
        """Removes the order.

        :param order_id: id of the order.

        :raises OrderReferenced: when delete is refused.
        :raises OrderNotFound: when the order is missing.
        """
        self.calls.append(f"delete:{order_id.value}")
        if self.delete_error:
            raise self.delete_error


def _client_with_fake(
        fake: _FakeOrderService,
        sheets: InMemorySheetRepository | None = None,
):
    """Handles client with fake.

    :param fake: the fake.

    :return: context manager yielding test client and authorization headers.
    """
    sheet_repo = sheets or InMemorySheetRepository()
    return authenticated_client({
        dependencies.get_order_service: lambda: fake,
        dependencies.get_sheet_repository: lambda: sheet_repo,
    })


def _product_payload() -> dict:
    """Handles product payload.

    :return: the dict result.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    from backend.server.product import product_to_dto

    return {
        "product": product_to_dto(
            prepared.product,
            prepared.productions,
        ).model_dump(mode="json"),
        "count": 2,
    }


def _payload_with_duplicate_page_block() -> dict:
    """Builds a payload whose blocks repeat one page specification.

    :return: quote or save body with two equal blocks.
    """
    payload = _product_payload()
    block = payload["product"]["blocks"][0]
    payload["product"]["blocks"] = [block, block]
    return payload


_DUPLICATE_PAGE_DETAIL = "Product: спецификация страницы повторяется"


def test_orders_missing_token_401():
    """Handles test orders missing token 401.
    """
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, _):
        response = client.get("/api/orders")
        assert response.status_code == 401


def test_quote_200_and_save_not_called():
    """Handles test quote 200 and save not called.
    """
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders/quote",
            headers=headers,
            json=_product_payload())
        assert response.status_code == 200
        body = response.json()
        assert set(body) == {
            "product_price",
            "order_price",
            "income",
            "impositions"}
        assert "save:" not in " ".join(fake.calls)


def test_save_returns_id():
    """Handles test save returns id.
    """
    fake = _FakeOrderService(save_id=OrderID(42))
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders",
            headers=headers,
            json=_product_payload())
        assert response.status_code == 200
        assert response.json() == {"id": 42}


def test_save_passes_description_to_service():
    """Handles test save passes description to service.
    """
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["description"] = "листовка"
        client.post("/api/orders", headers=headers, json=payload)
        assert fake.calls == ["save:2:листовка"]


def test_get_order_404():
    """Handles test get order 404.
    """
    fake = _FakeOrderService(get_error=OrderNotFound("take", OrderID(1)))
    with _client_with_fake(fake) as (client, headers):
        response = client.get("/api/orders/1", headers=headers)
        assert response.status_code == 404


def test_list_limit_query():
    """Handles test list limit query.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(1, content_from_run(run, spec, count=1), sheets=ctx.sheets)
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    fake = _FakeOrderService(orders=(order,))
    with _client_with_fake(fake, sheets) as (client, headers):
        response = client.get("/api/orders?limit=1", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert fake.calls == ["list:1"]


def test_bad_product_422():
    """Handles test bad product 422.
    """
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["blocks"] = []
        response = client.post("/api/orders/quote", headers=headers, json=payload)
        assert response.status_code == 422


def test_save_409_on_allocation_failure():
    """Handles test save 409 on allocation failure.
    """
    fake = _FakeOrderService(save_error=OrderIdOccupied("save", OrderID(3)))
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders",
            headers=headers,
            json=_product_payload())
        assert response.status_code == 409


def test_quote_404_on_key_error():
    """Handles test quote 404 on key error.
    """
    fake = _FakeOrderService(quote_error=CatalogNotFound("missing printer"))
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders/quote",
            headers=headers,
            json=_product_payload())
        assert response.status_code == 404


def test_replace_returns_same_id():
    """Handles test replace returns same id.
    """
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["count"] = 5
        response = client.put("/api/orders/17", headers=headers, json=payload)
        assert response.status_code == 200
        assert response.json() == {"id": 17}
        assert fake.calls == ["replace:17:5:"]


def test_unknown_binding_type_is_422_and_does_not_save():
    """Unknown binding type is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "CLIP",
            "side": "LONG",
            "staple_id": 0,
            "staple_operator_id": 0,
            "staple_binder_id": 0,
            "staple_count": 1,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert "binding.type" in response.json()["detail"]
        assert not any(call.startswith("save:") for call in fake.calls)


def test_unknown_binding_side_is_422_and_does_not_save():
    """Unknown binding side is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "STAPLE",
            "side": "MIDDLE",
            "staple_id": 0,
            "staple_operator_id": 0,
            "staple_binder_id": 0,
            "staple_count": 1,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert "binding.side" in response.json()["detail"]
        assert not any(call.startswith("save:") for call in fake.calls)


def test_negative_binding_price_is_422_and_does_not_save():
    """Negative hardcover salary is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "HARDCOVER",
            "side": "LONG",
            "salary": "-1",
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert "неотрицательным" in response.json()["detail"]
        assert not any(call.startswith("save:") for call in fake.calls)


def test_get_and_list_return_binding():
    """GET and list return binding on the product; absent binding is null."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    staple_binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(1),
        operator_id=StapleOperatorID(2),
        binder_id=StapleBinderID(3),
        staple_count=1,
    )
    with_binding = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(0),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=staple_binding,
    )
    bound_order = make_order(
        5,
        OrderContent(
            product=with_binding,
            count=1,
            description="",
            productions=prepared.productions,
        ),
        sheets=ctx.sheets,
    )
    plain_order = make_order(
        6,
        content_from_run(run, spec, count=1),
        sheets=ctx.sheets,
    )
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    fake = _FakeOrderService(orders=(bound_order, plain_order))
    with _client_with_fake(fake, sheets) as (client, headers):
        expected_binding = {
            "type": "STAPLE",
            "side": "LONG",
            "staple_id": 1,
            "staple_operator_id": 2,
            "staple_binder_id": 3,
            "staple_count": 1,
        }
        get_response = client.get("/api/orders/5", headers=headers)
        assert get_response.status_code == 200
        assert get_response.json()["product"]["binding"] == expected_binding
        assert get_response.json()["product"]["blocks"][0]["count"] == (
            with_binding.pages[spec]
        )

        list_response = client.get("/api/orders?limit=2", headers=headers)
        assert list_response.status_code == 200
        items = list_response.json()
        by_id = {item["id"]: item for item in items}
        assert by_id[5]["product"]["binding"] == expected_binding
        assert by_id[6]["product"]["binding"] is None


def test_get_and_list_return_spiral_binding():
    """GET and list return spiral binding with spring_id, without material_price."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    spiral_binding = SpiralBinding(
        side=BindingSide.SHORT,
        spring_id=SpringID(4),
        operator_id=SpiralOperatorID(5),
        binder_id=SpiralBinderID(6),
        spring_count=1,
    )
    with_binding = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(0),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=spiral_binding,
    )
    bound_order = make_order(
        8,
        OrderContent(
            product=with_binding,
            count=1,
            description="",
            productions=prepared.productions,
        ),
        sheets=ctx.sheets,
    )
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    fake = _FakeOrderService(orders=(bound_order,))
    with _client_with_fake(fake, sheets) as (client, headers):
        expected_binding = {
            "type": "SPIRAL",
            "side": "SHORT",
            "spring_id": 4,
            "spiral_operator_id": 5,
            "spiral_binder_id": 6,
            "spring_count": 1,
        }
        get_response = client.get("/api/orders/8", headers=headers)
        assert get_response.status_code == 200
        assert get_response.json()["product"]["binding"] == expected_binding

        list_response = client.get("/api/orders?limit=1", headers=headers)
        assert list_response.status_code == 200
        assert list_response.json()[0]["product"]["binding"] == expected_binding


def test_duplicate_page_spec_quote_is_422_and_does_not_save():
    """Quote rejects two blocks with one page specification."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders/quote",
            headers=headers,
            json=_payload_with_duplicate_page_block(),
        )
        assert response.status_code == 422
        assert response.json()["detail"] == _DUPLICATE_PAGE_DETAIL
        assert not any(call.startswith("save:") for call in fake.calls)


def test_duplicate_page_spec_save_is_422_and_does_not_save():
    """Save rejects two blocks with one page specification."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        response = client.post(
            "/api/orders",
            headers=headers,
            json=_payload_with_duplicate_page_block(),
        )
        assert response.status_code == 422
        assert response.json()["detail"] == _DUPLICATE_PAGE_DETAIL
        assert not any(call.startswith("save:") for call in fake.calls)


def test_duplicate_page_spec_replace_is_422_and_does_not_replace():
    """Replace rejects two blocks with one page specification."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        response = client.put(
            "/api/orders/17",
            headers=headers,
            json=_payload_with_duplicate_page_block(),
        )
        assert response.status_code == 422
        assert response.json()["detail"] == _DUPLICATE_PAGE_DETAIL
        assert not any(call.startswith("replace:") for call in fake.calls)


def test_staple_missing_staple_id_is_422_and_does_not_save():
    """STAPLE without staple_id is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "STAPLE",
            "side": "LONG",
            "staple_operator_id": 0,
            "staple_binder_id": 0,
            "staple_count": 1,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert "staple_id" in response.json()["detail"]
        assert not any(call.startswith("save:") for call in fake.calls)


def test_staple_count_zero_is_422_and_does_not_save():
    """STAPLE with staple_count 0 is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "STAPLE",
            "side": "LONG",
            "staple_id": 0,
            "staple_operator_id": 0,
            "staple_binder_id": 0,
            "staple_count": 0,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert not any(call.startswith("save:") for call in fake.calls)


def test_spiral_count_zero_is_422_and_does_not_save():
    """SPIRAL with spring_count 0 is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "SPIRAL",
            "side": "LONG",
            "spring_id": 0,
            "spiral_operator_id": 0,
            "spiral_binder_id": 0,
            "spring_count": 0,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert not any(call.startswith("save:") for call in fake.calls)


def test_spiral_missing_spring_count_is_422_and_does_not_save():
    """SPIRAL without spring_count is rejected before save."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        payload["product"]["binding"] = {
            "type": "SPIRAL",
            "side": "LONG",
            "spring_id": 0,
            "spiral_operator_id": 0,
            "spiral_binder_id": 0,
        }
        response = client.post("/api/orders", headers=headers, json=payload)
        assert response.status_code == 422
        assert "spring_count" in response.json()["detail"]
        assert not any(call.startswith("save:") for call in fake.calls)


def test_replace_404_when_missing():
    """Handles test replace 404 when missing.
    """
    fake = _FakeOrderService(
        replace_error=OrderNotFound("replace", OrderID(8)),
    )
    with _client_with_fake(fake) as (client, headers):
        response = client.put(
            "/api/orders/8",
            headers=headers,
            json=_product_payload())
        assert response.status_code == 404


def test_save_and_replace_invoke_order_service():
    """Successful POST and PUT invoke save and replace on OrderService."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()

        save = client.post("/api/orders", headers=headers, json=payload)
        assert save.status_code == 200
        assert any(call.startswith("save:") for call in fake.calls)

        replace = client.put("/api/orders/17", headers=headers, json=payload)
        assert replace.status_code == 200
        assert any(call.startswith("replace:") for call in fake.calls)


def test_delete_order_204():
    """DELETE without reference conflict returns 204 and calls service.delete."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        response = client.delete("/api/orders/3", headers=headers)
        assert response.status_code == 204
        assert response.content == b""
        assert fake.calls == ["delete:3"]


def test_delete_order_409_when_referenced():
    """DELETE when OrderReferenced is raised returns 409 with detail."""
    fake = _FakeOrderService(
        delete_error=OrderReferenced(OrderID(7)),
    )
    with _client_with_fake(fake) as (client, headers):
        response = client.delete("/api/orders/7", headers=headers)
        assert response.status_code == 409
        assert response.json()["detail"] == "delete: заказ указан в эталоне, id=7"


def test_delete_order_404_when_missing():
    """DELETE when the order is missing returns 404."""
    fake = _FakeOrderService(
        delete_error=OrderNotFound("delete", OrderID(99)),
    )
    with _client_with_fake(fake) as (client, headers):
        response = client.delete("/api/orders/99", headers=headers)
        assert response.status_code == 404


def test_delete_order_missing_token_401():
    """DELETE without Authorization returns 401."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, _):
        response = client.delete("/api/orders/1")
        assert response.status_code == 401


def test_get_order_blocks_include_press_sheet_id():
    """GET order exposes press_sheet_id on each product block, not press_sheet."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    order = make_order(11, content_from_run(run, spec, count=1), sheets=ctx.sheets)
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    fake = _FakeOrderService(orders=(order,))
    with _client_with_fake(fake, sheets) as (client, headers):
        response = client.get("/api/orders/11", headers=headers)
        assert response.status_code == 200
        expected_id = prepared.productions[spec].press_sheet.value
        blocks = response.json()["product"]["blocks"]
        assert blocks
        for block in blocks:
            assert block["press_sheet_id"] == expected_id
            assert "press_sheet" not in block


def test_legacy_press_sheet_without_id_is_422():
    """Legacy nested press_sheet without press_sheet_id is rejected with 422."""
    fake = _FakeOrderService()
    with _client_with_fake(fake) as (client, headers):
        payload = _product_payload()
        block = dict(payload["product"]["blocks"][0])
        sheet_id = block.pop("press_sheet_id")
        block["press_sheet"] = {"id": sheet_id, "paper": {}, "format": {}}
        payload["product"]["blocks"] = [block]
        response = client.post("/api/orders/quote", headers=headers, json=payload)
        assert response.status_code == 422
        assert fake.calls == []


def test_quote_list_get_and_report_do_not_save_or_replace():
    """Quote and GET order routes do not call save or replace."""
    run, _, _, _, ctx, spec = build_worked_run()
    order = make_order(1, content_from_run(run, spec, count=1), sheets=ctx.sheets)
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    fake = _FakeOrderService(orders=(order,))
    with _client_with_fake(fake, sheets) as (client, headers):

        assert client.post(
            "/api/orders/quote",
            headers=headers,
            json=_product_payload(),
        ).status_code == 200
        assert client.get("/api/orders", headers=headers).status_code == 200
        assert client.get("/api/orders/1", headers=headers).status_code == 200
        assert client.get("/api/orders/1/report", headers=headers).status_code == 200
        assert not any(
            call.startswith("save:") or call.startswith("replace:")
            for call in fake.calls
        )
