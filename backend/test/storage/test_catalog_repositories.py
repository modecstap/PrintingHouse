"""Catalog ``take`` protocols backed by SQL."""

from collections.abc import Callable
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.new_core.equipment.cutter import CutterID
from backend.new_core.equipment.laminator import LaminatorID
from backend.new_core.equipment.printer import Printer, PrinterID, PrinterPrices
from backend.new_core.equipment.printer_repository import (
    PrinterIdOccupied,
    PrinterNotFound,
)
from backend.new_core.materials.film_repository import FilmNotFound
from backend.new_core.materials.sheet_repository import SheetNotFound
from backend.new_core.materials.spring import (
    BobbinSpring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.order.binding import BindingSide, SpiralBinding
from backend.new_core.order.order import OrderContent
from backend.new_core.order.product import Product
from backend.new_core.materials.spring_repository import SpringNotFound
from backend.new_core.format import Format
from backend.new_core.chroma import Chroma, ChromaID
from backend.new_core.edges import Edges, EdgesID
from backend.new_core.values.percent import Percent
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.personal.cutter_operator import CutterOperatorID
from backend.new_core.personal.laminator_operator import LaminatorOperatorID
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.personal.press_operator_repository import PressOperatorNotFound
from backend.storage.equipment.cutter_repository import SqlCutterRepository
from backend.storage.equipment.laminator_repository import (
    SqlLaminatorRepository,
)
from backend.storage.equipment.printer_repository import SqlPrinterRepository
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.materials.tables import FilmRow, SheetRow
from backend.storage.part.tables import PartRow
from backend.storage.personal.cutter_operator_repository import (
    SqlCutterOperatorRepository,
)
from backend.storage.personal.laminator_operator_repository import (
    SqlLaminatorOperatorRepository,
)
from backend.storage.personal.press_operator_repository import (
    SqlPressOperatorRepository,
)
from backend.test.new_core.test_print_run import build_worked_run
from backend.new_core.values.money import Money
from backend.test.storage.catalog_insert import (
    DEFAULT_CHROMA,
    insert_catalogs_from_ctx,
    insert_chroma,
)
from backend.test.storage.helpers import (
    content_from_run,
    make_order,
    sample_printer,
    zero_printer_prices,
)


__all__ = [
    "test_catalog_take_round_trips_domain_objects",
    "test_catalog_take_missing_raises_key_error",
    "test_printer_save_list_delete_round_trip",
    "test_printer_save_replace_take_round_trip",
    "test_edges_add_take_all_replace_take_round_trip",
    "test_chroma_add_take_all_replace_take_round_trip",
    "test_film_add_take_all_replace_take_round_trip",
    "test_spring_add_take_all_replace_take_round_trip",
    "test_spring_delete_free_row",
    "test_sheet_add_take_all_replace_take_round_trip",
    "test_sheet_round_trip_fractional_thickness",
    "test_sheet_distinct_paper_types_dedup_and_sort",
    "test_sheet_distinct_paper_densities_dedup_and_sort",
    "test_film_distinct_film_densities_dedup_and_sort",
    "test_material_catalog_take_missing_raises_key_error",
    "test_material_catalog_replace_missing_raises_key_error",
    "test_equipment_or_staff_catalog_replace_missing_raises_key_error",
    "test_material_catalog_delete_missing_raises_key_error",
    "test_delete_sheet_referenced_by_part_raises_integrity_error",
    "test_delete_film_referenced_by_part_raises_integrity_error",
]

def test_catalog_take_round_trips_domain_objects(db_session: Session):
    """Each catalog ``take`` reloads the inserted domain entity.

    :param db_session: the db session.
    """
    _, _, _, _, ctx = build_worked_run()
    insert_catalogs_from_ctx(db_session, ctx)
    db_session.commit()

    printer = SqlPrinterRepository(db_session).take(PrinterID(1))
    assert printer == next(iter(ctx.printers.values()))

    assert SqlLaminatorRepository(db_session).take(LaminatorID(1)) == next(
        iter(ctx.laminators.values()),
    )
    assert SqlCutterRepository(db_session).take(CutterID(1)) == next(
        iter(ctx.cutters.values()),
    )
    assert SqlPressOperatorRepository(db_session).take(
        PressOperatorID(1)) == next(
        iter(
            ctx.press_operators.values()), )
    assert SqlLaminatorOperatorRepository(db_session).take(
        LaminatorOperatorID(1),
    ) == next(iter(ctx.laminator_operators.values()))
    assert SqlCutterOperatorRepository(db_session).take(
        CutterOperatorID(1)) == next(
        iter(
            ctx.cutter_operators.values()), )


def test_catalog_take_missing_raises_printer_not_found(db_session: Session):
    """Unknown catalog ids raise ``PrinterNotFound``.

    :param db_session: the db session.
    """
    with pytest.raises(PrinterNotFound):
        SqlPrinterRepository(db_session).take(PrinterID(404))


def test_printer_save_list_delete_round_trip(db_session: Session):
    """``save``, ``take_all``, and ``delete`` change the printer catalog.

    :param db_session: the db session.
    """
    repo = SqlPrinterRepository(db_session)
    printer = sample_printer(10, "№ 10")
    repo.save(printer)
    db_session.commit()
    assert repo.take_all() == (printer,)
    repo.delete(PrinterID(10))
    db_session.commit()
    with pytest.raises(PrinterNotFound):
        repo.take(PrinterID(10))

    repo.save(printer)
    db_session.commit()
    with pytest.raises(PrinterIdOccupied):
        repo.save(printer)


def test_printer_save_replace_take_round_trip(db_session: Session):
    """``save``, ``replace``, and ``take`` round-trip a printer.

    :param db_session: the db session.
    """
    repo = SqlPrinterRepository(db_session)
    printer = sample_printer(12, "№ 12")
    repo.save(printer)
    db_session.commit()

    updated = Printer(
        id=PrinterID(12),
        name="renamed",
        prices=PrinterPrices(
            startup=Money(Decimal("10")),
            cyan=Money(Decimal("20")),
            magenta=Money(Decimal("30")),
            yellow=Money(Decimal("40")),
            black=Money(Decimal("50")),
        ),
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(PrinterID(12)) == updated


def test_edges_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip edges.

    :param db_session: the db session.
    """
    repo = SqlEdgesRepository(db_session)
    first_id = repo.add("std", 2, 5)
    second_id = repo.add("wide", 3, 11)
    db_session.commit()
    assert first_id != second_id
    assert len(repo.take_all()) == 2

    updated = Edges(
        id=first_id,
        name="renamed",
        bleeds=4,
        spacing=6,
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(first_id) == updated


def test_chroma_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip chroma.

    :param db_session: the db session.
    """
    repo = SqlChromaRepository(db_session)
    first_id = repo.add("4+0", 100, 100, 100, 100)
    second_id = repo.add("4+4", 200, 200, 200, 200)
    db_session.commit()
    assert first_id != second_id
    assert len(repo.take_all()) == 2

    updated = Chroma(
        id=first_id,
        name="4+1",
        cyan=Percent(100),
        magenta=Percent(100),
        yellow=Percent(100),
        black=Percent(200),
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(first_id) == updated


def test_spring_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip springs.

    :param db_session: the db session.
    """
    repo = SqlSpringRepository(db_session)
    bobbin_id = repo.add(
        "бабина",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        length=None,
    )
    strip_id = repo.add(
        "полоска",
        Money(Decimal("40")),
        SpringKind.STRIP,
        length=500,
    )
    db_session.commit()
    assert bobbin_id != strip_id
    all_springs = repo.take_all()
    assert len(all_springs) == 2
    assert isinstance(all_springs[0], BobbinSpring)
    assert isinstance(all_springs[1], StripSpring)

    updated = StripSpring(
        strip_id,
        "полоска 2",
        Money(Decimal("50")),
        length=600,
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(strip_id) == updated


def test_spring_delete_free_row(db_session: Session):
    """A spring with no order references can be deleted.

    :param db_session: the db session.
    """
    repo = SqlSpringRepository(db_session)
    spring_id = repo.add(
        "temp",
        Money(Decimal("1")),
        SpringKind.BOBBIN,
        length=None,
    )
    db_session.commit()
    repo.delete(spring_id)
    db_session.commit()
    with pytest.raises(SpringNotFound):
        repo.take(spring_id)


def test_film_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip a film.

    :param db_session: the db session.
    """
    repo = SqlFilmRepository(db_session)
    price = Money(Decimal("1.25"))
    first_id = repo.add("dup", price, 50)
    second_id = repo.add("dup", price, 50)
    db_session.commit()
    assert first_id != second_id
    assert len(repo.take_all()) == 2

    updated = Film(
        id=first_id,
        name="renamed",
        price=Money(Decimal("2")),
        density=FilmDensity(60),
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(first_id) == updated


def test_sheet_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip a sheet.

    :param db_session: the db session.
    """
    repo = SqlSheetRepository(db_session)
    paper = Paper(
        density=PaperDensity(100),
        thickness=Decimal(1),
        type=PaperType("dup"),
        price_per_kilo=Money(Decimal("10")),
    )
    fmt = Format(name="SRA3", height=450, width=320)
    first_id = repo.add(paper, fmt)
    second_id = repo.add(paper, fmt)
    db_session.commit()
    assert first_id != second_id
    assert len(repo.take_all()) == 2

    updated = Sheet(
        id=first_id,
        paper=Paper(
            density=PaperDensity(120),
            thickness=Decimal(2),
            type=PaperType("new"),
            price_per_kilo=Money(Decimal("12")),
        ),
        format=Format(name="A2", height=594, width=420),
    )
    repo.replace(updated)
    db_session.commit()
    assert repo.take(first_id) == updated


def test_sheet_round_trip_fractional_thickness(db_session: Session):
    """Fractional and whole thickness values round-trip through storage.

    :param db_session: the db session.
    """
    repo = SqlSheetRepository(db_session)
    fractional = Paper(
        density=PaperDensity(80),
        thickness=Decimal("0.15"),
        type=PaperType("тонкая"),
        price_per_kilo=Money(Decimal("10")),
    )
    fmt = Format(name="SRA3", height=450, width=320)
    sheet_id = repo.add(fractional, fmt)
    db_session.commit()
    loaded = repo.take(sheet_id)
    assert loaded.paper.thickness == Decimal("0.15")

    whole_id = repo.add(
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("целая"),
            Money(
                Decimal("5"))),
        fmt,
    )
    db_session.commit()
    whole = repo.take(whole_id)
    assert whole.paper.thickness.quantize(Decimal("0.01")) == Decimal("1.00")


def test_sheet_distinct_paper_types_dedup_and_sort(db_session: Session):
    """``distinct_paper_types`` deduplicates canonical values and sorts

    :param db_session: the db session.
    """
    repo = SqlSheetRepository(db_session)
    paper = Paper(
        density=PaperDensity(100),
        thickness=Decimal(1),
        type=PaperType("офсет"),
        price_per_kilo=Money(Decimal("10")),
    )
    fmt_a = Format(name="SRA3", height=450, width=320)
    fmt_b = Format(name="A2", height=594, width=420)
    repo.add(paper, fmt_a)
    repo.add(paper, fmt_b)
    fmt_repo = SqlFormatRepository(db_session)
    db_session.add(
        SheetRow(
            paper_density=80,
            paper_thickness=Decimal(1),
            paper_name="  офсет  ",
            paper_price_per_kilo=Decimal("5"),
            format_id=fmt_repo.find_or_add(Format("A3", 420, 297)),
        ),
    )
    db_session.add(
        SheetRow(
            paper_density=90,
            paper_thickness=Decimal(1),
            paper_name="мелованная",
            paper_price_per_kilo=Decimal("6"),
            format_id=fmt_repo.find_or_add(Format("A4", 297, 210)),
        ),
    )
    db_session.commit()
    assert repo.distinct_paper_types() == ("мелованная", "офсет")


def test_sheet_distinct_paper_densities_dedup_and_sort(db_session: Session):
    """``distinct_paper_densities`` deduplicates values and sorts ascending.

    :param db_session: the db session.
    """
    repo = SqlSheetRepository(db_session)
    paper = Paper(
        density=PaperDensity(100),
        thickness=Decimal(1),
        type=PaperType("офсет"),
        price_per_kilo=Money(Decimal("10")),
    )
    fmt_a = Format(name="SRA3", height=450, width=320)
    fmt_b = Format(name="A2", height=594, width=420)
    repo.add(paper, fmt_a)
    repo.add(paper, fmt_b)
    fmt_repo = SqlFormatRepository(db_session)
    db_session.add(
        SheetRow(
            paper_density=80,
            paper_thickness=Decimal(1),
            paper_name="офсет",
            paper_price_per_kilo=Decimal("5"),
            format_id=fmt_repo.find_or_add(Format("A3", 420, 297)),
        ),
    )
    db_session.add(
        SheetRow(
            paper_density=120,
            paper_thickness=Decimal(1),
            paper_name="мелованная",
            paper_price_per_kilo=Decimal("6"),
            format_id=fmt_repo.find_or_add(Format("A4", 297, 210)),
        ),
    )
    db_session.commit()
    assert repo.distinct_paper_densities() == (80, 100, 120)


def test_film_distinct_film_densities_dedup_and_sort(db_session: Session):
    """``distinct_film_densities`` deduplicates values and sorts ascending.

    :param db_session: the db session.
    """
    repo = SqlFilmRepository(db_session)
    price = Money(Decimal("1"))
    repo.add("a", price, 80)
    repo.add("b", price, 80)
    db_session.add(FilmRow(name="c", price=Decimal("2"), density=50))
    db_session.add(FilmRow(name="d", price=Decimal("3"), density=120))
    db_session.commit()
    assert repo.distinct_film_densities() == (50, 80, 120)


@pytest.mark.parametrize(
    ("repo_factory", "missing_id"),
    [
        (SqlFilmRepository, FilmID(404)),
        (SqlSheetRepository, SheetID(404)),
        (SqlSpringRepository, SpringID(404)),
    ],
)
def test_material_catalog_take_missing_raises_key_error(
    db_session: Session,
    repo_factory: Callable[[Session], Any],
    missing_id: FilmID | SheetID | SpringID,
):
    """Unknown film or sheet ids raise catalog not-found errors.

    :param db_session: the db session.
    :param repo_factory: the repo factory.
    :param missing_id: id of the missing.
    """
    repo = repo_factory(db_session)
    with pytest.raises((FilmNotFound, SheetNotFound, SpringNotFound)):
        repo.take(missing_id)


@pytest.mark.parametrize(
    ("repo_factory", "entity"),
    [
        (
            SqlFilmRepository,
            Film(
                id=FilmID(404),
                name="x",
                price=Money(Decimal("1")),
                density=FilmDensity(1),
            ),
        ),
        (
            SqlSheetRepository,
            Sheet(
                id=SheetID(404),
                paper=Paper(
                    PaperDensity(1),
                    Decimal(1),
                    PaperType("x"),
                    Money(Decimal("1")),
                ),
                format=Format("f", 1, 1),
            ),
        ),
    ],
)
def test_material_catalog_replace_missing_raises_key_error(
    db_session: Session,
    repo_factory: Callable[[Session], Any],
    entity: Film | Sheet,
):
    """``replace`` on a missing film or sheet raises ``FilmNotFound``/``SheetNotFound``.

    :param db_session: the db session.
    :param repo_factory: the repo factory.
    :param entity: the entity.
    """
    repo = repo_factory(db_session)
    with pytest.raises((FilmNotFound, SheetNotFound)):
        repo.replace(entity)


@pytest.mark.parametrize(
    ("repo_factory", "entity"),
    [
        (
            SqlPrinterRepository,
            Printer(
                id=PrinterID(404),
                name="x",
                prices=PrinterPrices(
                    startup=Money(Decimal("1")),
                    cyan=Money(Decimal("0")),
                    magenta=Money(Decimal("0")),
                    yellow=Money(Decimal("0")),
                    black=Money(Decimal("0")),
                ),
            ),
        ),
        (
            SqlPressOperatorRepository,
            PressOperator(
                id=PressOperatorID(404),
                name="x",
                salary_by_operation=Money(Decimal("1")),
            ),
        ),
    ],
)
def test_equipment_or_staff_catalog_replace_missing_raises_key_error(
    db_session: Session,
    repo_factory: Callable[[Session], Any],
    entity: Printer | PressOperator,
):
    """``replace`` on a missing printer or press operator

    :param db_session: the db session.
    :param repo_factory: the repo factory.
    :param entity: the entity.
    """
    repo = repo_factory(db_session)
    with pytest.raises((PrinterNotFound, PressOperatorNotFound)):
        repo.replace(entity)


@pytest.mark.parametrize(
    ("repo_factory", "missing_id"),
    [
        (SqlFilmRepository, FilmID(404)),
        (SqlSheetRepository, SheetID(404)),
        (SqlSpringRepository, SpringID(404)),
    ],
)
def test_material_catalog_delete_missing_raises_key_error(
    db_session: Session,
    repo_factory: Callable[[Session], Any],
    missing_id: FilmID | SheetID | SpringID,
):
    """``delete`` on a missing film or sheet raises ``FilmNotFound``/``SheetNotFound``.

    :param db_session: the db session.
    :param repo_factory: the repo factory.
    :param missing_id: id of the missing.
    """
    repo = repo_factory(db_session)
    with pytest.raises((FilmNotFound, SheetNotFound, SpringNotFound)):
        repo.delete(missing_id)


def test_delete_sheet_referenced_by_part_raises_integrity_error(db_session: Session):
    """A sheet still referenced by ``parts.sheet_id`` cannot be removed.

    :param db_session: the db session.
    """
    SqlEdgesRepository(db_session).add("", 0, 0)
    insert_chroma(db_session, DEFAULT_CHROMA)
    db_session.flush()
    sheet_repo = SqlSheetRepository(db_session)
    sheet_id = sheet_repo.add(
        Paper(
            PaperDensity(100), Decimal(1), PaperType("press"), Money(
                Decimal("1"))), Format(
            "press", 300, 200), )
    db_session.flush()
    target_format_id = SqlFormatRepository(db_session).find_or_add(
        Format("target", 100, 100),
    )
    db_session.add(
        PartRow(
            count=1,
            format_id=target_format_id,
            sheet_id=sheet_id.value,
            edges_id=1,
            paper_type="press",
            paper_density=100,
            chroma_id=DEFAULT_CHROMA.id.value,
            lamination="DONT",
            film_id=None,
            die_cut=False,
        ),
    )
    db_session.commit()

    sheet_repo.delete(sheet_id)
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_delete_film_referenced_by_part_raises_integrity_error(db_session: Session):
    """A film still referenced by ``parts.film_id`` cannot be removed.

    :param db_session: the db session.
    """
    _, _, _, _, ctx = build_worked_run(with_laminate=True, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    film_id = next(iter(ctx.films.keys()))
    sheet = next(iter(ctx.sheets.values()))

    part = PartRow(
        count=1,
        format_id=SqlFormatRepository(db_session).find_or_add(
            Format("target", 100, 100),
        ),
        sheet_id=sheet.id.value,
        edges_id=1,
        paper_type=sheet.paper.type.value,
        paper_density=sheet.paper.density.value,
        chroma_id=DEFAULT_CHROMA.id.value,
        lamination="ONE_ZERO",
        film_id=film_id.value,
        die_cut=False,
    )
    db_session.add(part)
    db_session.commit()

    SqlFilmRepository(db_session).delete(film_id)
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_delete_spring_referenced_by_order_raises_integrity_error(
    db_session: Session,
):
    """A spring still referenced by ``orders.binding_spring_id`` cannot be removed.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    spring_repo = SqlSpringRepository(db_session)
    spring_id = spring_repo.add(
        "бабина",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        length=None,
    )
    db_session.flush()
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=spring_id,
        salary=Money(Decimal("1")),
    )
    spec = run.specification
    product = Product(
        parts_markup=Percent(0),
        pages={spec: run.page_needed},
        operations=(),
        binding=binding,
    )
    content = OrderContent(
        product=product,
        count=1,
        productions={spec: run.production},
    )
    order_repo = SqlOrderRepository(db_session)
    order_repo.save(make_order(50, content))
    db_session.commit()

    spring_repo.delete(spring_id)
    with pytest.raises(IntegrityError):
        db_session.commit()
