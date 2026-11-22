"""JSON mapping round-trip and validation rules."""

from dataclasses import replace

import pytest
from pydantic import ValidationError

from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.product import Product
from backend.new_core.values.percent import Percent
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.server.mapping import (
    order_to_dto,
    product_from_dto,
    product_to_dto,
    reference_from_dto,
    reference_to_dto,
)
from backend.server.schemas import ProductDto, ReferenceDto
from backend.test.new_core.test_print_run import build_worked_run, chroma_four_zero
from backend.test.storage.helpers import TEST_ORDER_CREATED_AT, product_from_run


__all__ = [
    "test_product_dto_embeds_press_sheet",
    "test_product_from_dto_round_trips_press_sheet",
    "test_specification_extra_fields_ignored",
    "test_unknown_kind_rejected",
    "test_block_markup_field_rejected",
    "test_dump_print_chroma_as_read_object",
    "test_order_id_dumps_as_int",
    "test_reference_round_trip",
]


def _product_with_die_cut():
    """Handles product with die cut.

    :return: the product and its production setups.
    """
    run, _, _, _, _ = build_worked_run(with_cut=False)
    spec = replace(run.specification, die_cut=True)
    setup = replace(
        run.production,
        die_cut=DieCut(operator_id=DieCutterOperatorID(2)),
    )
    prepared = product_from_run(run)
    product = Product(
        parts_markup=Percent(0),
        pages={spec: prepared.product.pages[run.specification]},
        operations=prepared.product.operations,
    )
    return product, {spec: setup}


def _sample_block() -> dict:
    """Handles sample block.

    :return: the dict result.
    """
    prepared = product_from_run(build_worked_run()[0])
    return product_to_dto(
        prepared.product,
        prepared.productions,
    ).model_dump()["blocks"][0]


def test_product_dto_embeds_press_sheet():
    """Handles test product dto embeds press sheet.
    """
    product, productions = _product_with_die_cut()
    dumped = product_to_dto(product, productions).model_dump()
    block = dumped["blocks"][0]
    assert "press_sheet" in block
    assert "id" in block["press_sheet"]
    assert "imposition" not in block
    laminate_ops = [
        op for op in block["operations"] if op["kind"] == "laminate"
    ]
    assert laminate_ops
    assert "film_id" not in laminate_ops[0]
    assert "lamination" not in laminate_ops[0]
    assert "film_id" in block["specification"]


def test_product_from_dto_round_trips_press_sheet():
    """Handles test product from dto round trips press sheet.
    """
    product, productions = _product_with_die_cut()
    restored, restored_setups = product_from_dto(
        product_to_dto(product, productions),
    )
    spec = next(iter(product.pages))
    assert restored.pages[spec] == product.pages[spec]
    assert restored_setups[spec].print.sheet == productions[spec].print.sheet
    assert spec.film_id == restored_setups[spec].laminate.film


def test_specification_extra_fields_ignored():
    """Handles test specification extra fields ignored.
    """
    prepared = product_from_run(build_worked_run()[0])
    dumped = product_to_dto(prepared.product, prepared.productions).model_dump()
    dumped["blocks"][0]["specification"]["ignored_field"] = 1
    dto = ProductDto.model_validate(dumped)
    restored, setups = product_from_dto(dto)
    spec = next(iter(prepared.product.pages))
    assert setups[spec].print.sheet == prepared.productions[spec].print.sheet
    assert restored.pages[spec] == prepared.product.pages[spec]


def test_unknown_kind_rejected():
    """Handles test unknown kind rejected.
    """
    sample = _sample_block()
    payload = {
        "parts_markup": 0,
        "blocks": [
            {
                "specification": sample["specification"],
                "press_sheet": sample["press_sheet"],
                "count": 1,
                "operations": [{"kind": "unknown", "operator_id": 1}],
            }
        ],
        "operations": [],
    }
    with pytest.raises(ValidationError):
        ProductDto.model_validate(payload)


def test_block_markup_field_rejected():
    """Handles test block markup field rejected.
    """
    sample = _sample_block()
    payload = {
        "parts_markup": 0,
        "blocks": [
            {
                "specification": sample["specification"],
                "press_sheet": sample["press_sheet"],
                "count": 1,
                "markup": 5,
                "operations": [],
            }
        ],
        "operations": [],
    }
    with pytest.raises(ValidationError):
        ProductDto.model_validate(payload)


def test_dump_print_chroma_as_read_object():
    """Print chroma serializes as id, name, and CMYK ints, not an enum name."""
    prepared = product_from_run(build_worked_run()[0])
    dto = product_to_dto(prepared.product, prepared.productions)
    chroma = dto.blocks[0].specification.chroma
    expected = chroma_four_zero()
    assert chroma.id == expected.id.value
    assert chroma.name == expected.name
    assert chroma.cyan == expected.cyan.value
    assert chroma.magenta == expected.magenta.value
    assert chroma.yellow == expected.yellow.value
    assert chroma.black == expected.black.value


def test_order_id_dumps_as_int():
    """Handles test order id dumps as int.
    """
    prepared = product_from_run(build_worked_run()[0])
    order = Order(
        id=OrderID(7),
        product=prepared.product,
        count=3,
        description="визитки",
        created_at=TEST_ORDER_CREATED_AT,
        productions=prepared.productions,
    )
    dto = order_to_dto(order)
    assert dto.id == 7
    assert dto.description == "визитки"
    assert dto.created_at == TEST_ORDER_CREATED_AT


def test_reference_round_trip():
    """Handles test reference round trip.
    """
    ref = reference_from_dto(
        ReferenceDto(name="n", description="d", order_id=5),
    )
    dto = reference_to_dto(ref)
    assert dto.order_id == 5
