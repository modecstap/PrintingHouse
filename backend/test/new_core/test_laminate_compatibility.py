"""Lamination compatibility when assembling print runs."""

import pytest

from backend.new_core.coating import Coating
from backend.new_core.edges import Edges
from backend.new_core.errors import InvalidInput
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition, Spread
from backend.new_core.materials.film import (
    FilmDensity,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.operations import Laminate, PageOperations
from backend.new_core.operations.laminate.compatibility import (
    reject_incompatible_lamination,
)
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.product import Lamination, PageSpecification
from backend.new_core.values.money import Money
from backend.new_core.order.print_run import PrintRunFactory
from backend.new_core.order.print_run.print_run import PrintRunID
from backend.test.new_core.in_memory_repositories import (
    InMemoryCutterRepository,
    InMemoryFilmRepository,
    InMemoryLaminatorRepository,
)
from backend.test.new_core.test_imposition import imposition_test_sheet
from backend.new_core.equipment.printer import PrinterID
from backend.new_core.operations.print.print import Print
from backend.new_core.personal.press_operator import PressOperatorID
from backend.test.new_core.test_print_run import build_worked_run, chroma_four_zero


def _print(sheet) -> Print:
    return Print(
        printer_id=PrinterID(1),
        operator_id=PressOperatorID(1),
        sheet=sheet,
    )


def _target(width: int, height: int) -> Format:
    return Format(name="t", width=width, height=height)


def _spec(
    target: Format,
    *,
    lamination: Lamination = Lamination.ONE_ONE,
    film_id: FilmID = FilmID(1),
) -> PageSpecification:
    sheet = imposition_test_sheet(200, 300)
    return PageSpecification(
        target=target,
        paper_type=sheet.paper.type,
        paper_density=sheet.paper.density,
        chroma=chroma_four_zero(),
        lamination=lamination,
        film_id=film_id,
        die_cut=False,
        edges=Edges(name="", bleeds=0, spacing=0),
    )


def _laminate_op(film_id: FilmID = FilmID(1)) -> Laminate:
    return Laminate(
        laminator_id=LaminatorID(1),
        operator_id=LaminatorOperatorID(1),
        film=film_id,
    )


def _roll_film(film_id: FilmID = FilmID(1)) -> RollFilm:
    return RollFilm(
        id=film_id,
        name="roll",
        price=Money.zero(),
        density=FilmDensity(77),
        coating=Coating("test"),
    )


def _packet_film(
    width: int,
    height: int,
    film_id: FilmID = FilmID(2),
) -> PacketFilm:
    return PacketFilm(
        id=film_id,
        name="packet",
        price=Money.zero(),
        density=FilmDensity(77),
        coating=Coating("test"),
        format=Format(name="packet", width=width, height=height),
    )


def _laminator(*, kind: LaminateKind) -> Laminator:
    return Laminator(
        id=LaminatorID(1),
        name="lam",
        startup=Money.zero(),
        kind=kind,
    )


def test_reject_roll_film_with_packet_laminator():
    with pytest.raises(
        InvalidInput,
        match=(
            "print_run: тип плёнки не совпадает с типом ламинатора, "
            "плёнка=ROLL, ламинатор=PACKET"
        ),
    ):
        reject_incompatible_lamination(
            _roll_film(),
            _laminator(kind=LaminateKind.PACKET),
            Lamination.ONE_ZERO,
            _target(100, 100),
        )


def test_reject_packet_film_on_one_zero():
    with pytest.raises(
        InvalidInput,
        match=r"print_run: пакетная плёнка допустима только при ламинации 1\+1",
    ):
        reject_incompatible_lamination(
            _packet_film(200, 200),
            _laminator(kind=LaminateKind.PACKET),
            Lamination.ONE_ZERO,
            _target(100, 100),
        )


def test_reject_packet_film_smaller_than_target_even_rotated():
    with pytest.raises(
        InvalidInput,
        match=(
            "print_run: формат пакетной плёнки меньше изделия, "
            "плёнка=120×80 мм, изделие=100×90 мм"
        ),
    ):
        reject_incompatible_lamination(
            _packet_film(120, 80),
            _laminator(kind=LaminateKind.PACKET),
            Lamination.ONE_ONE,
            _target(100, 90),
        )


def test_packet_film_one_one_matching_laminator_and_fitting_format_passes():
    reject_incompatible_lamination(
        _packet_film(100, 100),
        _laminator(kind=LaminateKind.PACKET),
        Lamination.ONE_ONE,
        _target(90, 100),
    )


def test_create_from_page_operations_sets_page_target():
    target = _target(90, 100)
    spec = _spec(target)
    sheet = imposition_test_sheet(200, 300)
    ops = PageOperations(
        press_sheet=sheet,
        print=_print(sheet),
        laminate=_laminate_op(),
        die_cut=None,
        cut=None,
    )
    spread = Spread.from_format(target, 1)
    imposition = Imposition(
        spread=spread,
        press_sheet=sheet,
        edges=spec.edges,
    )
    films = InMemoryFilmRepository(items={FilmID(1): _roll_film()})
    laminators = InMemoryLaminatorRepository(
        items={LaminatorID(1): _laminator(kind=LaminateKind.ROLL)},
    )
    factory = PrintRunFactory(
        InMemoryCutterRepository(),
        films,
        laminators,
    )
    run = factory.create_from_page_operations(
        PrintRunID(1),
        imposition,
        10,
        spec,
        ops,
    )
    assert run.page_target == target


def test_factory_rejects_roll_film_with_packet_laminator():
    target = _target(100, 100)
    spec = _spec(target, lamination=Lamination.ONE_ZERO)
    sheet = imposition_test_sheet(200, 300)
    ops = PageOperations(
        press_sheet=sheet,
        print=_print(sheet),
        laminate=_laminate_op(),
        die_cut=None,
        cut=None,
    )
    spread = Spread.from_format(target, 1)
    imposition = Imposition(
        spread=spread,
        press_sheet=sheet,
        edges=spec.edges,
    )
    films = InMemoryFilmRepository(items={FilmID(1): _roll_film()})
    laminators = InMemoryLaminatorRepository(
        items={LaminatorID(1): _laminator(kind=LaminateKind.PACKET)},
    )
    factory = PrintRunFactory(
        InMemoryCutterRepository(),
        films,
        laminators,
    )
    with pytest.raises(
        InvalidInput,
        match="плёнка=ROLL, ламинатор=PACKET",
    ):
        factory.create_from_page_operations(
            PrintRunID(1),
            imposition,
            10,
            spec,
            ops,
        )


def test_build_worked_run_carries_page_target():
    run, _, _, _, _, spec = build_worked_run()
    assert run.page_target == spec.target