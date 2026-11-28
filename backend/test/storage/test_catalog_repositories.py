"""Catalog ``take`` protocols backed by SQL."""

from collections.abc import Callable
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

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
from backend.new_core.format_repository import FormatNotFound
from backend.new_core.chroma import Chroma
from backend.new_core.chroma_repository import ChromaAlreadyExists, ChromaNotFound
from backend.new_core.edges import Edges
from backend.new_core.edges_repository import EdgesNotFound, EdgesTripleExists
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
from backend.storage.chroma.tables import ChromaRow
from backend.storage.edges.tables import EdgesRow
from backend.storage.format.tables import FormatRow
from backend.storage.part.mapping import load_page, persist_page
from backend.new_core.materials.factory import (
    FilmFactory,
    SheetFactory,
    SpringFactory,
)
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
    DEFAULT_EDGES,
    insert_catalogs_from_ctx,
    insert_chroma,
    insert_edges,
)
from backend.test.storage.helpers import (
    content_from_run,
    make_order,
    product_from_run,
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
    "test_format_take_all_empty",
    "test_format_take_all_ordered_by_id",
    "test_format_delete_removes_row",
    "test_format_delete_missing_raises_format_not_found",
    "test_format_find_or_add_reuses_same_triple",
    "test_format_find_or_add_different_name_same_size",
    "test_format_duplicate_triple_raises_integrity_error",
    "test_delete_format_referenced_by_sheet_raises_integrity_error",
    "test_delete_format_referenced_by_part_raises_integrity_error",
    "test_sheet_add_creates_format_row_and_round_trips",
    "test_persist_page_load_page_round_trips_target",
    "test_should_round_trip_edges_and_chroma_when_page_is_saved",
    "test_part_target_same_as_sheet_format_shares_one_catalog_row",
]


def _insert_film(
    repo: SqlFilmRepository,
    name: str,
    price: Money,
    density: int,
) -> FilmID:
    """Inserts a film via factory and save.

    :param repo: the film repository.
    :param name: the name.
    :param price: the price.
    :param density: the density.

    :return: the new film id.
    """
    film = FilmFactory(repo).create(name, price, density)
    repo.save(film)
    return film.id


def _insert_sheet(
    repo: SqlSheetRepository,
    paper: Paper,
    fmt: Format,
) -> SheetID:
    """Inserts a sheet via factory and save.

    :param repo: the sheet repository.
    :param paper: the paper.
    :param fmt: the format.

    :return: the new sheet id.
    """
    sheet = SheetFactory(repo).create(paper, fmt)
    repo.save(sheet)
    return sheet.id


def _insert_spring(
    repo: SqlSpringRepository,
    name: str,
    price: Money,
    kind: SpringKind,
    length: int | None,
) -> SpringID:
    """Inserts a spring via factory and save.

    :param repo: the spring repository.
    :param name: the name.
    :param price: the price.
    :param kind: bobbin or strip.
    :param length: strip length or ``None`` for bobbin.

    :return: the new spring id.
    """
    spring = SpringFactory(repo).create(name, price, kind, length)
    repo.save(spring)
    return spring.id


def _catalog_next_id(db_session: Session, sequence: str) -> int:
    """Returns the next id from a catalog sequence.

    :param db_session: the db session.
    :param sequence: sequence name.

    :return: the int result.
    """
    return int(
        db_session.execute(text(f"SELECT nextval('{sequence}')")).scalar_one(),
    )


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
    """``new``, ``all``, and ``delete`` round-trip edges values.

    :param db_session: the db session.
    """
    repo = SqlEdgesRepository(db_session)
    first = Edges("std", 2, 5)
    second = Edges("wide", 3, 11)
    repo.new(first)
    repo.new(second)
    db_session.commit()
    assert repo.all() == (first, second)

    with pytest.raises(EdgesTripleExists):
        repo.new(first)

    repo.delete(first)
    db_session.commit()
    assert repo.all() == (second,)

    with pytest.raises(EdgesNotFound):
        repo.delete(first)


def test_edges_find_or_add_reuses_same_value(db_session: Session):
    """``find_or_add`` returns the same id twice for an identical triple.

    :param db_session: the db session.
    """
    repo = SqlEdgesRepository(db_session)
    edges = Edges("std", 2, 5)
    first_id = repo.find_or_add(edges)
    second_id = repo.find_or_add(edges)
    db_session.commit()
    assert first_id == second_id
    assert len(repo.all()) == 1


def test_edges_find_or_add_different_name(db_session: Session):
    """Different names with the same bleeds and spacing are separate rows.

    :param db_session: the db session.
    """
    repo = SqlEdgesRepository(db_session)
    first_id = repo.find_or_add(Edges("std", 2, 5))
    second_id = repo.find_or_add(Edges("other", 2, 5))
    db_session.commit()
    assert first_id != second_id


def test_edges_duplicate_triple_raises_integrity_error(db_session: Session):
    """The unique constraint blocks two rows with the same triple.

    :param db_session: the db session.
    """
    db_session.add(EdgesRow(name="std", bleeds=2, spacing=5))
    db_session.flush()
    db_session.add(EdgesRow(name="std", bleeds=2, spacing=5))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_chroma_add_take_all_replace_take_round_trip(db_session: Session):
    """``new``, ``all``, and ``delete`` round-trip chroma values.

    :param db_session: the db session.
    """
    repo = SqlChromaRepository(db_session)
    first = Chroma(
        name="4+0",
        cyan=Percent(100),
        magenta=Percent(100),
        yellow=Percent(100),
        black=Percent(100),
    )
    second = Chroma(
        name="4+4",
        cyan=Percent(200),
        magenta=Percent(200),
        yellow=Percent(200),
        black=Percent(200),
    )
    repo.new(first)
    repo.new(second)
    db_session.commit()
    assert repo.all() == (first, second)

    with pytest.raises(ChromaAlreadyExists):
        repo.new(first)

    repo.delete(first)
    db_session.commit()
    assert repo.all() == (second,)

    with pytest.raises(ChromaNotFound):
        repo.delete(first)


def test_chroma_find_or_add_reuses_same_value(db_session: Session):
    """``find_or_add`` returns the same id twice for an identical tuple.

    :param db_session: the db session.
    """
    repo = SqlChromaRepository(db_session)
    chroma = Chroma(
        name="4+0",
        cyan=Percent(100),
        magenta=Percent(100),
        yellow=Percent(100),
        black=Percent(100),
    )
    first_id = repo.find_or_add(chroma)
    second_id = repo.find_or_add(chroma)
    db_session.commit()
    assert first_id == second_id
    assert len(repo.all()) == 1


def test_chroma_find_or_add_different_name(db_session: Session):
    """Different names with the same fills are separate rows.

    :param db_session: the db session.
    """
    repo = SqlChromaRepository(db_session)
    fills = (Percent(100), Percent(100), Percent(100), Percent(100))
    first_id = repo.find_or_add(Chroma(name="4+0", cyan=fills[0], magenta=fills[1], yellow=fills[2], black=fills[3]))
    second_id = repo.find_or_add(Chroma(name="4+1", cyan=fills[0], magenta=fills[1], yellow=fills[2], black=fills[3]))
    db_session.commit()
    assert first_id != second_id


def test_chroma_duplicate_tuple_raises_integrity_error(db_session: Session):
    """The unique constraint blocks two rows with the same tuple.

    :param db_session: the db session.
    """
    db_session.add(
        ChromaRow(
            name="4+0",
            cyan=100,
            magenta=100,
            yellow=100,
            black=100,
        ),
    )
    db_session.flush()
    db_session.add(
        ChromaRow(
            name="4+0",
            cyan=100,
            magenta=100,
            yellow=100,
            black=100,
        ),
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_spring_add_take_all_replace_take_round_trip(db_session: Session):
    """``add``, ``take_all``, ``replace``, and ``take`` round-trip springs.

    :param db_session: the db session.
    """
    repo = SqlSpringRepository(db_session)
    bobbin_id = _insert_spring(
        repo,
        "бабина",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        length=None,
    )
    strip_id = _insert_spring(
        repo,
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
    spring_id = _insert_spring(
        repo,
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
    first_id = _insert_film(repo, "dup", price, 50)
    second_id = _insert_film(repo, "dup", price, 50)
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
    first_id = _insert_sheet(repo, paper, fmt)
    second_id = _insert_sheet(repo, paper, fmt)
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
    sheet_id = _insert_sheet(repo, fractional, fmt)
    db_session.commit()
    loaded = repo.take(sheet_id)
    assert loaded.paper.thickness == Decimal("0.15")

    whole_id = _insert_sheet(
        repo,
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("целая"),
            Money(Decimal("5")),
        ),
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
    _insert_sheet(repo, paper, fmt_a)
    _insert_sheet(repo, paper, fmt_b)
    fmt_repo = SqlFormatRepository(db_session)
    db_session.add(
        SheetRow(
            id=_catalog_next_id(db_session, "sheet_id_seq"),
            paper_density=80,
            paper_thickness=Decimal(1),
            paper_name="  офсет  ",
            paper_price_per_kilo=Decimal("5"),
            format_id=fmt_repo.find_or_add(Format("A3", 420, 297)),
        ),
    )
    db_session.add(
        SheetRow(
            id=_catalog_next_id(db_session, "sheet_id_seq"),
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
    _insert_sheet(repo, paper, fmt_a)
    _insert_sheet(repo, paper, fmt_b)
    fmt_repo = SqlFormatRepository(db_session)
    db_session.add(
        SheetRow(
            id=_catalog_next_id(db_session, "sheet_id_seq"),
            paper_density=80,
            paper_thickness=Decimal(1),
            paper_name="офсет",
            paper_price_per_kilo=Decimal("5"),
            format_id=fmt_repo.find_or_add(Format("A3", 420, 297)),
        ),
    )
    db_session.add(
        SheetRow(
            id=_catalog_next_id(db_session, "sheet_id_seq"),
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
    _insert_film(repo, "a", price, 80)
    _insert_film(repo, "b", price, 80)
    db_session.add(
        FilmRow(
            id=_catalog_next_id(db_session, "film_id_seq"),
            name="c",
            price=Decimal("2"),
            density=50,
        ),
    )
    db_session.add(
        FilmRow(
            id=_catalog_next_id(db_session, "film_id_seq"),
            name="d",
            price=Decimal("3"),
            density=120,
        ),
    )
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
    edges_id = insert_edges(db_session, DEFAULT_EDGES)
    chroma_id = insert_chroma(db_session, DEFAULT_CHROMA)
    db_session.flush()
    sheet_repo = SqlSheetRepository(db_session)
    sheet_id = _insert_sheet(
        sheet_repo,
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("press"),
            Money(Decimal("1")),
        ),
        Format("press", 300, 200),
    )
    db_session.flush()
    target_format_id = SqlFormatRepository(db_session).find_or_add(
        Format("target", 100, 100),
    )
    db_session.add(
        PartRow(
            count=1,
            format_id=target_format_id,
            sheet_id=sheet_id.value,
            edges_id=edges_id,
            paper_type="press",
            paper_density=100,
            chroma_id=chroma_id,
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
    edges_id = SqlEdgesRepository(db_session).find_or_add(DEFAULT_EDGES)
    chroma_id = SqlChromaRepository(db_session).find_or_add(DEFAULT_CHROMA)

    part = PartRow(
        count=1,
        format_id=SqlFormatRepository(db_session).find_or_add(
            Format("target", 100, 100),
        ),
        sheet_id=sheet.id.value,
        edges_id=edges_id,
        paper_type=sheet.paper.type.value,
        paper_density=sheet.paper.density.value,
        chroma_id=chroma_id,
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
    spring_id = _insert_spring(
        spring_repo,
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


def test_format_take_all_empty(db_session: Session):
    """An empty formats table yields an empty ``take_all``.

    :param db_session: the db session.
    """
    assert SqlFormatRepository(db_session).all() == ()


def test_format_take_all_ordered_by_id(db_session: Session):
    """``take_all`` returns rows in ascending table id order.

    :param db_session: the db session.
    """
    repo = SqlFormatRepository(db_session)
    first = Format("A4", 297, 210)
    second = Format("A3", 420, 297)
    repo.find_or_add(first)
    repo.find_or_add(second)
    db_session.commit()

    assert repo.all() == (first, second)


def test_format_delete_removes_row(db_session: Session):
    """``delete`` removes the matching catalog row.

    :param db_session: the db session.
    """
    repo = SqlFormatRepository(db_session)
    target = Format("A4", 297, 210)
    repo.find_or_add(target)
    other = Format("A3", 420, 297)
    repo.find_or_add(other)
    db_session.commit()

    repo.delete(target)
    db_session.commit()

    assert repo.all() == (other,)


def test_format_delete_missing_raises_format_not_found(db_session: Session):
    """``delete`` on an absent triple raises ``FormatNotFound``.

    :param db_session: the db session.
    """
    repo = SqlFormatRepository(db_session)
    with pytest.raises(FormatNotFound):
        repo.delete(Format("A4", 297, 210))


def test_format_find_or_add_reuses_same_triple(db_session: Session):
    """``find_or_add`` returns the same id for an identical triple.

    :param db_session: the db session.
    """
    repo = SqlFormatRepository(db_session)
    fmt = Format("A4", 297, 210)
    first_id = repo.find_or_add(fmt)
    second_id = repo.find_or_add(fmt)
    db_session.commit()

    assert first_id == second_id
    assert len(repo.all()) == 1


def test_format_find_or_add_different_name_same_size(db_session: Session):
    """Same height and width with different names are separate rows.

    :param db_session: the db session.
    """
    repo = SqlFormatRepository(db_session)
    first_id = repo.find_or_add(Format("A4", 297, 210))
    second_id = repo.find_or_add(Format("B4", 297, 210))
    db_session.commit()

    assert first_id != second_id
    assert len(repo.all()) == 2


def test_format_duplicate_triple_raises_integrity_error(db_session: Session):
    """The unique constraint blocks two rows with the same triple.

    :param db_session: the db session.
    """
    db_session.add(FormatRow(name="A4", height=297, width=210))
    db_session.flush()
    db_session.add(FormatRow(name="A4", height=297, width=210))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_delete_format_referenced_by_sheet_raises_integrity_error(
    db_session: Session,
):
    """A format still referenced by ``sheets.format_id`` cannot be removed.

    :param db_session: the db session.
    """
    fmt = Format("press", 300, 200)
    fmt_repo = SqlFormatRepository(db_session)
    sheet_repo = SqlSheetRepository(db_session)
    _insert_sheet(
        sheet_repo,
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("press"),
            Money(Decimal("1")),
        ),
        fmt,
    )
    db_session.commit()

    fmt_repo.delete(fmt)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    assert fmt_repo.all() == (fmt,)


def test_delete_format_referenced_by_part_raises_integrity_error(
    db_session: Session,
):
    """A format still referenced by ``parts.format_id`` cannot be removed.

    :param db_session: the db session.
    """
    edges_id = insert_edges(db_session, DEFAULT_EDGES)
    chroma_id = insert_chroma(db_session, DEFAULT_CHROMA)
    fmt = Format("target", 100, 100)
    fmt_repo = SqlFormatRepository(db_session)
    fmt_id = fmt_repo.find_or_add(fmt)
    sheet_repo = SqlSheetRepository(db_session)
    sheet_id = _insert_sheet(
        sheet_repo,
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("press"),
            Money(Decimal("1")),
        ),
        Format("sheet", 400, 300),
    )
    db_session.flush()
    db_session.add(
        PartRow(
            count=1,
            format_id=fmt_id,
            sheet_id=sheet_id.value,
            edges_id=edges_id,
            paper_type="press",
            paper_density=100,
            chroma_id=chroma_id,
            lamination="DONT",
            film_id=None,
            die_cut=False,
        ),
    )
    db_session.commit()

    fmt_repo.delete(fmt)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    assert fmt in fmt_repo.all()


def test_sheet_add_creates_format_row_and_round_trips(db_session: Session):
    """Saving a sheet with a new format inserts a catalog row and round-trips.

    :param db_session: the db session.
    """
    fmt_repo = SqlFormatRepository(db_session)
    fmt = Format("catalog", 450, 320)
    assert fmt_repo.all() == ()

    sheet_repo = SqlSheetRepository(db_session)
    paper = Paper(
        PaperDensity(100),
        Decimal(1),
        PaperType("dup"),
        Money(Decimal("10")),
    )
    sheet_id = _insert_sheet(sheet_repo, paper, fmt)
    db_session.commit()

    assert fmt_repo.all() == (fmt,)
    assert sheet_repo.take(sheet_id).format == fmt


def test_persist_page_load_page_round_trips_target(db_session: Session):
    """``persist_page`` and ``load_page`` preserve ``PageSpecification.target``.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run)
    spec = run.specification
    setup = prepared.productions[spec]
    count = prepared.product.pages[spec]

    with db_session.begin():
        part_id = persist_page(db_session, spec, count, setup)

    loaded_spec, loaded_count, _ = load_page(db_session, part_id)
    assert loaded_spec.target == spec.target
    assert loaded_count == count


def test_should_round_trip_edges_and_chroma_when_page_is_saved(db_session: Session):
    """``persist_page`` and ``load_page`` round-trip edges and chroma by value.

    :param db_session: the db session.
    """
    run, _, _, _, ctx = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run)
    spec = run.specification
    setup = prepared.productions[spec]
    count = prepared.product.pages[spec]
    edges_repo = SqlEdgesRepository(db_session)
    chroma_repo = SqlChromaRepository(db_session)

    with db_session.begin():
        part_id = persist_page(db_session, spec, count, setup)

    loaded_spec, loaded_count, _ = load_page(db_session, part_id)
    assert loaded_spec.edges == spec.edges
    assert loaded_spec.chroma == spec.chroma
    assert loaded_count == count
    edges_after_first = len(edges_repo.all())
    chroma_after_first = len(chroma_repo.all())

    persist_page(db_session, spec, count, setup)
    db_session.commit()

    assert len(edges_repo.all()) == edges_after_first
    assert len(chroma_repo.all()) == chroma_after_first


def test_part_target_same_as_sheet_format_shares_one_catalog_row(
    db_session: Session,
):
    """Sheet and part pointing at the same triple share one ``formats`` row.

    :param db_session: the db session.
    """
    edges_id = insert_edges(db_session, DEFAULT_EDGES)
    chroma_id = insert_chroma(db_session, DEFAULT_CHROMA)
    shared = Format("shared", 300, 200)
    fmt_repo = SqlFormatRepository(db_session)
    sheet_repo = SqlSheetRepository(db_session)
    sheet_id = _insert_sheet(
        sheet_repo,
        Paper(
            PaperDensity(100),
            Decimal(1),
            PaperType("press"),
            Money(Decimal("1")),
        ),
        shared,
    )
    db_session.flush()
    part_format_id = fmt_repo.find_or_add(shared)
    db_session.add(
        PartRow(
            count=1,
            format_id=part_format_id,
            sheet_id=sheet_id.value,
            edges_id=edges_id,
            paper_type="press",
            paper_density=100,
            chroma_id=chroma_id,
            lamination="DONT",
            film_id=None,
            die_cut=False,
        ),
    )
    db_session.commit()

    assert len(fmt_repo.all()) == 1
    assert fmt_repo.all() == (shared,)
