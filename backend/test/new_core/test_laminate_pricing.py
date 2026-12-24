"""Laminate pricing delegates to film costs and validates compatibility."""

from decimal import Decimal

from backend.new_core.coating import Coating
from backend.new_core.edges import Edges
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.format import Format
from backend.new_core.imposition import Imposition, Spread
from backend.new_core.materials.film import (
    FilmDensity,
    FilmID,
    LaminateKind,
    PacketFilm,
)
from backend.new_core.order.print_run.print_run import PrintRun, PrintRunID
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.pricing.laminate_pricing import LaminatePricing
from backend.new_core.product import Lamination
from backend.new_core.values.money import Money
from backend.test.new_core.test_imposition import imposition_test_sheet
from backend.test.new_core.test_print_run import (
    build_worked_run,
    chroma_zero_zero,
    pricing_strategy_factory,
)


def test_laminate_pricing_roll_matches_worked_run_fixture():
    """Roll film on the default worked run prices meterage for two press sheets."""
    run, _, laminate, _, ctx, _ = build_worked_run(
        lamination=Lamination.ONE_ZERO,
        press_price=0,
        printer_startup=0,
        chroma=chroma_zero_zero(),
        with_cut=False,
    )
    assert laminate is not None
    report = pricing_strategy_factory(ctx).create(laminate, run).report()

    assert report.material == Money(Decimal("1.98"))
    assert report.work == Money(Decimal(8))
    assert report.startup == Money(Decimal(10))
    assert report.markup == Money.zero()


def test_laminate_pricing_packet_ignores_meterage_and_sides():
    """Packet film: material price×times, work salary×times, startup once."""
    target = Format(name="product", width=90, height=140)
    sheet = imposition_test_sheet(200, 300)
    imposition = Imposition(
        spread=Spread.from_format(target, 1),
        press_sheet=sheet.id,
        edges=Edges(name="нет", bleeds=0, spacing=0),
    )
    run = PrintRun(PrintRunID(1), imposition, page_needed=10, page_target=target)
    film = PacketFilm(
        id=FilmID(1),
        name="packet",
        price=Money(Decimal(10)),
        density=FilmDensity(80),
        coating=Coating("Матовая"),
        format=Format(name="pack", width=320, height=450),
    )
    laminator = Laminator(
        id=LaminatorID(1),
        name="packet",
        startup=Money(Decimal(7)),
        kind=LaminateKind.PACKET,
    )
    operator = LaminatorOperator(
        id=LaminatorOperatorID(1),
        name="op",
        salary_by_operation=Money(Decimal(4)),
    )
    pricing = LaminatePricing(
        laminator=laminator,
        operator=operator,
        lamination=Lamination.ONE_ONE,
        film=film,
        print_run=run,
        times=3,
        sheet=sheet,
    )

    report = pricing.report()

    assert report.startup == Money(Decimal(7))
    assert report.markup == Money.zero()