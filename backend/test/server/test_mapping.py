"""JSON mapping round-trip and validation rules."""

from dataclasses import replace
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.new_core.equipment.spiral_binder import SpiralBinderID
from backend.new_core.equipment.staple_binder import StapleBinderID
from backend.new_core.materials.spring import SpringID
from backend.new_core.materials.staple import StapleID
from backend.new_core.personal.spiral_operator import SpiralOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorID
from backend.new_core.product import BindingSide, Product, SpiralBinding, StapleBinding
from backend.new_core.values.money import Money
from backend.new_core.operations.die_cut.die_cut import DieCut
from backend.new_core.order.order import OrderContent
from backend.new_core.values.percent import Percent
from backend.new_core.personal.die_cutter_operator import DieCutterOperatorID
from backend.new_core.errors import InvalidInput
from backend.server.order.mapping import order_to_dto
from backend.server.product import (
    BindingDto,
    ProductDto,
    product_from_dto,
    product_to_dto,
)
from backend.server.reference import (
    ReferenceDto,
    reference_from_dto,
    reference_to_dto,
)
from backend.test.new_core.in_memory_repositories import InMemorySheetRepository
from backend.test.new_core.test_print_run import build_worked_run, chroma_four_zero
from backend.test.storage.helpers import (
    TEST_ORDER_CREATED_AT,
    make_order,
    product_from_run,
)


__all__ = [
    "test_product_binding_round_trips",
    "test_product_binding_markup_round_trips",
    "test_product_dto_omitted_binding_markup_defaults_to_zero",
    "test_product_spiral_binding_round_trips",
    "test_staple_binding_dto_rejects_salary",
    "test_staple_binding_dto_rejects_spring_count",
    "test_spiral_binding_dto_rejects_missing_spring_count",
    "test_spiral_binding_dto_rejects_staple_id",
    "test_omitted_binding_stays_absent",
    "test_product_dto_embeds_press_sheet",
    "test_product_from_dto_round_trips_press_sheet",
    "test_specification_extra_fields_ignored",
    "test_page_operations_array_rejected",
    "test_block_markup_field_rejected",
    "test_page_missing_print_rejected",
    "test_page_partial_cut_rejected",
    "test_page_print_kind_rejected",
    "test_dump_print_chroma_as_read_object",
    "test_order_id_dumps_as_int",
    "test_reference_round_trip",
    "test_product_from_dto_rejects_duplicate_page_specification",
]


def _product_with_die_cut():
    """Handles product with die cut.

    :return: the product and its page operations.
    """
    run, _, _, _, ctx, spec = build_worked_run(with_cut=False)
    die_cut_spec = replace(spec, die_cut=True)
    prepared = product_from_run(run, spec)
    ops = replace(
        prepared.productions[spec],
        die_cut=DieCut(operator_id=DieCutterOperatorID(2)),
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={die_cut_spec: prepared.product.pages[spec]},
        operations=prepared.product.operations,
    )
    return product, {die_cut_spec: ops}


def _sample_block() -> dict:
    """Handles sample block.

    :return: the dict result.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    sheets = InMemorySheetRepository(items=dict(ctx.sheets))
    return product_to_dto(
        prepared.product,
        prepared.productions,
        sheets,
    ).model_dump()["blocks"][0]


def _product_payload(block: dict) -> dict:
    """Builds a minimal product payload around one block.

    :param block: serialized page block.

    :return: the product dict.
    """
    return {
        "parts_markup": 0,
        "binding_markup": 0,
        "blocks": [block],
        "operations": [],
    }


def test_product_binding_round_trips():
    """Binding type, side, and money survive product JSON round-trip."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(1),
        operator_id=StapleOperatorID(2),
        binder_id=StapleBinderID(3),
        staple_count=2,
    )
    product = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(0),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=binding,
    )
    dto = product_to_dto(product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets)))
    dumped = dto.model_dump()
    assert set(dumped["binding"]) == {
        "type",
        "side",
        "staple_id",
        "staple_operator_id",
        "staple_binder_id",
        "staple_count",
    }
    restored, _ = product_from_dto(dto)
    assert restored.binding == binding
    assert restored.pages[spec] == prepared.product.pages[spec]


def test_product_binding_markup_round_trips():
    """binding_markup survives product JSON round-trip."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    binding = StapleBinding(
        side=BindingSide.LONG,
        staple_id=StapleID(1),
        operator_id=StapleOperatorID(2),
        binder_id=StapleBinderID(3),
        staple_count=2,
    )
    product = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(15),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=binding,
    )
    dto = product_to_dto(product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets)))
    assert dto.binding_markup == 15
    restored, _ = product_from_dto(dto)
    assert restored.binding_markup == Percent(15)
    assert restored.pages[spec] == prepared.product.pages[spec]


def test_product_dto_omitted_binding_markup_defaults_to_zero():
    """Legacy JSON without binding_markup maps to zero on the product."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    payload = product_to_dto(prepared.product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets))).model_dump()
    del payload["binding_markup"]
    dto = ProductDto.model_validate(payload)
    restored, _ = product_from_dto(dto)
    assert restored.binding_markup == Percent(0)


def test_product_spiral_binding_round_trips():
    """Spiral binding exposes spring_id and omits material_price in JSON."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=SpringID(7),
        operator_id=SpiralOperatorID(4),
        binder_id=SpiralBinderID(5),
        spring_count=3,
    )
    product = Product(
        parts_markup=prepared.product.parts_markup,
        binding_markup=Percent(0),
        pages=prepared.product.pages,
        operations=prepared.product.operations,
        binding=binding,
    )
    dto = product_to_dto(product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets)))
    dumped = dto.model_dump()
    assert set(dumped["binding"]) == {
        "type",
        "side",
        "spring_id",
        "spiral_operator_id",
        "spiral_binder_id",
        "spring_count",
    }
    assert dumped["binding"] == {
        "type": "SPIRAL",
        "side": "LONG",
        "spring_id": 7,
        "spiral_operator_id": 4,
        "spiral_binder_id": 5,
        "spring_count": 3,
    }
    restored, _ = product_from_dto(dto)
    assert restored.binding == binding
    assert restored.pages[spec] == prepared.product.pages[spec]


def test_staple_binding_dto_rejects_salary():
    """STAPLE with salary is rejected at DTO validation."""
    with pytest.raises(ValidationError):
        BindingDto.model_validate(
            {
                "type": "STAPLE",
                "side": "LONG",
                "staple_id": 0,
                "staple_operator_id": 0,
                "staple_binder_id": 0,
                "staple_count": 1,
                "salary": "10",
            }
        )


def test_staple_binding_dto_rejects_spring_count():
    """STAPLE with spring_count is rejected at DTO validation."""
    with pytest.raises(ValidationError):
        BindingDto.model_validate(
            {
                "type": "STAPLE",
                "side": "LONG",
                "staple_id": 0,
                "staple_operator_id": 0,
                "staple_binder_id": 0,
                "staple_count": 1,
                "spring_count": 1,
            }
        )


def test_spiral_binding_dto_rejects_missing_spring_count():
    """SPIRAL without spring_count is rejected at DTO validation."""
    with pytest.raises(ValidationError):
        BindingDto.model_validate(
            {
                "type": "SPIRAL",
                "side": "LONG",
                "spring_id": 1,
                "spiral_operator_id": 0,
                "spiral_binder_id": 0,
            }
        )


def test_spiral_binding_dto_rejects_staple_id():
    """SPIRAL with staple_id is rejected at DTO validation."""
    with pytest.raises(ValidationError):
        BindingDto.model_validate(
            {
                "type": "SPIRAL",
                "side": "LONG",
                "spring_id": 1,
                "spiral_operator_id": 0,
                "spiral_binder_id": 0,
                "spring_count": 1,
                "staple_id": 0,
            }
        )


def test_product_from_dto_rejects_duplicate_page_specification():
    """Two blocks with the same specification are rejected on the product."""
    block = _sample_block()
    payload = _product_payload(block)
    payload["blocks"] = [block, block]
    with pytest.raises(
        InvalidInput,
        match=r"^Product: спецификация страницы повторяется$",
    ):
        product_from_dto(ProductDto.model_validate(payload))


def test_omitted_binding_stays_absent():
    """Missing or null binding maps to no binding on the product."""
    block = _sample_block()
    payload_without = _product_payload(block)
    product, _ = product_from_dto(ProductDto.model_validate(payload_without))
    assert product.binding is None

    payload_null = dict(payload_without)
    payload_null["binding"] = None
    product_null, _ = product_from_dto(ProductDto.model_validate(payload_null))
    assert product_null.binding is None


def test_product_dto_embeds_press_sheet():
    """Press sheet is on the block; laminate ids omit film on the operation."""
    run, _, _, _, ctx, spec = build_worked_run(with_cut=False)
    die_cut_spec = replace(spec, die_cut=True)
    prepared = product_from_run(run, spec)
    ops = replace(
        prepared.productions[spec],
        die_cut=DieCut(operator_id=DieCutterOperatorID(2)),
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={die_cut_spec: prepared.product.pages[spec]},
        operations=prepared.product.operations,
    )
    productions = {die_cut_spec: ops}
    dumped = product_to_dto(
        product,
        productions,
        InMemorySheetRepository(items=dict(ctx.sheets)),
    ).model_dump()
    block = dumped["blocks"][0]
    assert "press_sheet" in block
    assert "id" in block["press_sheet"]
    assert "imposition" not in block
    assert block["laminate"] is not None
    assert "kind" not in block["laminate"]
    assert "film_id" not in block["laminate"]
    assert "lamination" not in block["laminate"]
    assert "film_id" in block["specification"]


def test_product_from_dto_round_trips_press_sheet():
    """Handles test product from dto round trips press sheet.
    """
    run, _, _, _, ctx, spec = build_worked_run(with_cut=False)
    die_cut_spec = replace(spec, die_cut=True)
    prepared = product_from_run(run, spec)
    ops = replace(
        prepared.productions[spec],
        die_cut=DieCut(operator_id=DieCutterOperatorID(2)),
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={die_cut_spec: prepared.product.pages[spec]},
        operations=prepared.product.operations,
    )
    productions = {die_cut_spec: ops}
    restored, restored_setups = product_from_dto(
        product_to_dto(
            product,
            productions,
            InMemorySheetRepository(items=dict(ctx.sheets)),
        ),
    )
    spec = next(iter(product.pages))
    assert restored.pages[spec] == product.pages[spec]
    assert restored_setups[spec].press_sheet == productions[spec].press_sheet
    laminate = restored_setups[spec].laminate
    assert laminate is not None
    assert spec.film_id == laminate.film


def test_specification_extra_fields_ignored():
    """Handles test specification extra fields ignored.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    dumped = product_to_dto(prepared.product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets))).model_dump()
    dumped["blocks"][0]["specification"]["ignored_field"] = 1
    dto = ProductDto.model_validate(dumped)
    restored, setups = product_from_dto(dto)
    spec = next(iter(prepared.product.pages))
    assert setups[spec].press_sheet == prepared.productions[spec].press_sheet
    assert restored.pages[spec] == prepared.product.pages[spec]


def test_page_operations_array_rejected():
    """Legacy page ``operations`` arrays fail schema validation."""
    sample = _sample_block()
    block = {
        "specification": sample["specification"],
        "press_sheet": sample["press_sheet"],
        "count": 1,
        "operations": [{"kind": "unknown", "operator_id": 1}],
    }
    with pytest.raises(ValidationError):
        ProductDto.model_validate(_product_payload(block))


def test_block_markup_field_rejected():
    """Unknown block fields are rejected."""
    sample = _sample_block()
    block = dict(sample)
    block["markup"] = 5
    with pytest.raises(ValidationError):
        ProductDto.model_validate(_product_payload(block))


def test_page_missing_print_rejected():
    """A block without ``print`` fails schema validation."""
    sample = _sample_block()
    block = {key: value for key, value in sample.items() if key != "print"}
    with pytest.raises(ValidationError):
        ProductDto.model_validate(_product_payload(block))


def test_page_partial_cut_rejected():
    """Cut with only ``cutter_id`` is a schema error."""
    sample = _sample_block()
    block = dict(sample)
    block["cut"] = {"cutter_id": 1}
    with pytest.raises(ValidationError):
        ProductDto.model_validate(_product_payload(block))


def test_page_print_kind_rejected():
    """Nested print objects must not carry ``kind``."""
    sample = _sample_block()
    block = dict(sample)
    block["print"] = dict(block["print"])
    block["print"]["kind"] = "print"
    with pytest.raises(ValidationError):
        ProductDto.model_validate(_product_payload(block))


def test_dump_print_chroma_as_read_object():
    """Print chroma serializes as name and CMYK ints, not an enum name."""
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    dto = product_to_dto(prepared.product, prepared.productions, InMemorySheetRepository(items=dict(ctx.sheets)))
    chroma = dto.blocks[0].specification.chroma
    expected = chroma_four_zero()
    assert chroma.name == expected.name
    assert chroma.cyan == expected.cyan.value
    assert chroma.magenta == expected.magenta.value
    assert chroma.yellow == expected.yellow.value
    assert chroma.black == expected.black.value


def test_order_id_dumps_as_int():
    """Handles test order id dumps as int.
    """
    run, _, _, _, ctx, spec = build_worked_run()
    prepared = product_from_run(run, spec)
    order = make_order(
        7,
        OrderContent(
            product=prepared.product,
            count=3,
            description="визитки",
            productions=prepared.productions,
        ),
        sheets=ctx.sheets,
        created_at=TEST_ORDER_CREATED_AT,
    )
    dto = order_to_dto(order, InMemorySheetRepository(items=dict(ctx.sheets)))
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