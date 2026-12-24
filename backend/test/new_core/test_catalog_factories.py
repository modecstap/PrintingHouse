"""Catalog factories assign ids from the repository."""

from decimal import Decimal

from backend.new_core.equipment.printer import PrinterFactory
from backend.new_core.equipment.printer import PrinterID, PrinterPrices
from backend.new_core.errors import InvalidInput
import pytest

from backend.new_core.coating import Coating
from backend.new_core.format import Format
from backend.new_core.materials.film import FilmDensity, FilmFactory, LaminateKind, PacketFilm
from backend.new_core.materials.sheet import SheetFactory
from backend.new_core.materials.spring import SpringFactory
from backend.new_core.materials.film import FilmID
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import SheetID
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.personal.press_operator import PressOperatorFactory
from backend.new_core.personal.press_operator import PressOperatorID
from backend.new_core.values.money import Money
from backend.test.new_core.in_memory_repositories import (
    InMemoryFilmRepository,
    InMemoryPressOperatorRepository,
    InMemoryPrinterRepository,
    InMemorySheetRepository,
    InMemorySpringRepository,
)


__all__ = [
    "test_printer_factory_assigns_sequential_ids",
    "test_press_operator_factory_assigns_id_from_repo",
    "test_sheet_factory_assigns_sequential_ids",
    "test_film_factory_assigns_sequential_ids",
    "test_spring_factory_assigns_sequential_ids",
]

def test_printer_factory_assigns_sequential_ids() -> None:
    """Handles test printer factory assigns sequential ids.
    """
    repo = InMemoryPrinterRepository()
    factory = PrinterFactory(repo)
    money = Money(Decimal("1"))

    prices = PrinterPrices(
        startup=money,
        cyan=money,
        magenta=money,
        yellow=money,
        black=money,
    )
    first = factory.new(name="P1", prices=prices)
    second = factory.new(name="P2", prices=prices)

    assert first.id == PrinterID(0)
    assert second.id == PrinterID(1)


def test_press_operator_factory_assigns_id_from_repo() -> None:
    """Handles test press operator factory assigns id from repo.
    """
    repo = InMemoryPressOperatorRepository()
    factory = PressOperatorFactory(repo)

    operator = factory.new(
        name="Op",
        salary_by_operation=Money(Decimal("100")),
    )

    assert operator.id == PressOperatorID(0)


def test_sheet_factory_assigns_sequential_ids() -> None:
    """SheetFactory takes ids starting at zero from the repository."""
    repo = InMemorySheetRepository()
    factory = SheetFactory(repo)
    paper = Paper(
        density=PaperDensity(100),
        thickness=Decimal(1),
        type=PaperType("офсет"),
        price_per_kilo=Money(Decimal("10")),
    )
    fmt = Format(name="A4", height=297, width=210)

    first = factory.new(paper, fmt)
    second = factory.new(paper, fmt)

    assert first.id == SheetID(0)
    assert second.id == SheetID(1)


def test_film_factory_assigns_sequential_ids() -> None:
    """FilmFactory takes ids starting at zero from the repository."""
    repo = InMemoryFilmRepository()
    factory = FilmFactory(repo)
    price = Money(Decimal("1"))

    coating = Coating("Матовая")
    first = factory.new("a", price, FilmDensity(50), coating, LaminateKind.ROLL)
    second = factory.new("b", price, FilmDensity(80), coating, LaminateKind.ROLL)

    assert first.id == FilmID(0)
    assert second.id == FilmID(1)


def test_spring_factory_assigns_sequential_ids() -> None:
    """SpringFactory takes ids starting at zero from the repository."""
    repo = InMemorySpringRepository()
    factory = SpringFactory(repo)
    price = Money(Decimal("1"))

    first = factory.create("бабина", price, SpringKind.BOBBIN, None, 9)
    second = factory.create(
        "полоска",
        price,
        SpringKind.STRIP,
        length=500,
        diameter=9,
    )

    assert first.id == SpringID(0)
    assert second.id == SpringID(1)


def test_film_factory_rejects_roll_with_format() -> None:
    repo = InMemoryFilmRepository()
    factory = FilmFactory(repo)
    fmt = Format("A4", 297, 210)
    coating = Coating("Матовая")

    with pytest.raises(InvalidInput, match="у рулонной плёнки не должно быть формата"):
        factory.new(
            "x",
            Money(Decimal("1")),
            FilmDensity(50),
            coating,
            LaminateKind.ROLL,
            fmt,
        )


def test_film_factory_rejects_packet_without_format() -> None:
    repo = InMemoryFilmRepository()
    factory = FilmFactory(repo)
    coating = Coating("Матовая")

    with pytest.raises(InvalidInput, match="у пакетной плёнки должен быть формат"):
        factory.new(
            "x",
            Money(Decimal("1")),
            FilmDensity(50),
            coating,
            LaminateKind.PACKET,
            None,
        )


def test_film_factory_builds_packet_film() -> None:
    repo = InMemoryFilmRepository()
    factory = FilmFactory(repo)
    fmt = Format("A4", 297, 210)
    coating = Coating("Матовая")

    film = factory.new(
        "pkt",
        Money(Decimal("2")),
        FilmDensity(40),
        coating,
        LaminateKind.PACKET,
        fmt,
    )

    assert isinstance(film, PacketFilm)
    assert film.format == fmt
