"""Catalog ``take`` protocols backed by SQL."""

from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.new_core.materials.film import FilmID
from backend.new_core.materials.spring import SpringID, SpringKind
from backend.new_core.equipment.spiral_binder import SpiralBinderFactory
from backend.new_core.personal.spiral_operator import SpiralOperatorFactory
from backend.new_core.product import BindingSide, Product, SpiralBinding
from backend.new_core.order.order import OrderContent
from backend.new_core.format import Format
from backend.new_core.chroma import Chroma
from backend.new_core.edges import Edges
from backend.new_core.values.percent import Percent
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.paper_density import PaperDensity
from backend.new_core.materials.paper_type import PaperType
from backend.new_core.materials.sheet import SheetID
from backend.storage.chroma.chroma_repository import SqlChromaRepository
from backend.storage.edges.edges_repository import SqlEdgesRepository
from backend.storage.format.format_repository import SqlFormatRepository
from backend.storage.chroma.tables import ChromaRow
from backend.storage.edges.tables import EdgesRow
from backend.storage.format.tables import FormatRow
from backend.storage.part.mapping import load_page, persist_page
from backend.new_core.materials.film import FilmFactory
from backend.new_core.materials.sheet import SheetFactory
from backend.new_core.materials.spring import SpringFactory
from backend.storage.materials.film_repository import SqlFilmRepository
from backend.storage.materials.sheet_repository import SqlSheetRepository
from backend.storage.materials.spring_repository import SqlSpringRepository
from backend.storage.equipment.spiral_binder_repository import SqlSpiralBinderRepository
from backend.storage.personal.spiral_operator_repository import SqlSpiralOperatorRepository
from backend.storage.order.repository import SqlOrderRepository
from backend.storage.materials.tables import FilmRow, SheetRow
from backend.storage.part.tables import PartRow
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
    WORKED_PAGE_COUNT,
    make_order,
    page_operations_from_run,
    product_from_run,
)


__all__ = [
    "test_edges_find_or_add_reuses_same_value",
    "test_edges_find_or_add_different_name",
    "test_edges_duplicate_triple_raises_integrity_error",
    "test_chroma_find_or_add_reuses_same_value",
    "test_chroma_find_or_add_different_name",
    "test_chroma_duplicate_tuple_raises_integrity_error",
    "test_sheet_round_trip_fractional_thickness",
    "test_sheet_distinct_paper_types_dedup_and_sort",
    "test_sheet_distinct_paper_densities_dedup_and_sort",
    "test_film_distinct_film_densities_dedup_and_sort",
    "test_delete_sheet_referenced_by_part_raises_integrity_error",
    "test_delete_film_referenced_by_part_raises_integrity_error",
    "test_delete_spring_referenced_by_order_raises_integrity_error",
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


def _insert_film(repo: SqlFilmRepository, name: str, price: Money, density: int) -> FilmID:
    film = FilmFactory(repo).create(name, price, density)
    repo.save(film)
    return film.id


def _insert_sheet(repo: SqlSheetRepository, paper: Paper, fmt: Format) -> SheetID:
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
    spring = SpringFactory(repo).create(name, price, kind, length)
    repo.save(spring)
    return spring.id


def _catalog_next_id(db_session: Session, sequence: str) -> int:
    return int(db_session.execute(text(f"SELECT nextval('{sequence}')")).scalar_one())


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


def test_sheet_round_trip_fractional_thickness(db_session: Session):
    """Whole-number sheet thickness maps through SQL numeric as ``1.00``.

    :param db_session: the db session.
    """
    repo = SqlSheetRepository(db_session)
    fmt = Format(name="SRA3", height=450, width=320)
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
    _, _, _, _, ctx, _spec = build_worked_run(with_laminate=True, with_cut=False)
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
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    spring_repo = SqlSpringRepository(db_session)
    spring_id = _insert_spring(
        spring_repo,
        "бабина",
        Money(Decimal("100")),
        SpringKind.BOBBIN,
        length=None,
    )
    spiral_operator_repo = SqlSpiralOperatorRepository(db_session)
    operator = SpiralOperatorFactory(spiral_operator_repo).create(
        "оператор",
        Money(Decimal("1")),
    )
    spiral_operator_repo.save(operator)
    spiral_binder_repo = SqlSpiralBinderRepository(db_session)
    binder = SpiralBinderFactory(spiral_binder_repo).create(
        "станок",
        Money.zero(),
    )
    spiral_binder_repo.save(binder)
    db_session.flush()
    binding = SpiralBinding(
        side=BindingSide.LONG,
        spring_id=spring_id,
        operator_id=operator.id,
        binder_id=binder.id,
    )
    product = Product(
        parts_markup=Percent(0),
        binding_markup=Percent(0),
        pages={spec: WORKED_PAGE_COUNT},
        operations=(),
        binding=binding,
    )
    content = OrderContent(
        product=product,
        count=1,
        productions={spec: page_operations_from_run(run)},
    )
    order_repo = SqlOrderRepository(db_session)
    order_repo.save(make_order(50, content))
    db_session.commit()

    spring_repo.delete(spring_id)
    with pytest.raises(IntegrityError):
        db_session.commit()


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
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run, spec)
    count = prepared.product.pages[spec]

    with db_session.begin():
        part_id = persist_page(
            db_session,
            spec,
            count,
            run.imposition.press_sheet,
            run.operations,
        )

    loaded_spec, loaded_count, _sheet, _ops = load_page(db_session, part_id)
    assert loaded_spec.target == spec.target
    assert loaded_count == count


def test_should_round_trip_edges_and_chroma_when_page_is_saved(db_session: Session):
    """``persist_page`` and ``load_page`` round-trip edges and chroma by value.

    :param db_session: the db session.
    """
    run, _, _, _, ctx, spec = build_worked_run(with_laminate=False, with_cut=False)
    insert_catalogs_from_ctx(db_session, ctx)
    prepared = product_from_run(run, spec)
    count = prepared.product.pages[spec]
    edges_repo = SqlEdgesRepository(db_session)
    chroma_repo = SqlChromaRepository(db_session)

    with db_session.begin():
        part_id = persist_page(
            db_session,
            spec,
            count,
            run.imposition.press_sheet,
            run.operations,
        )

    loaded_spec, loaded_count, _sheet, _ops = load_page(db_session, part_id)
    assert loaded_spec.edges == spec.edges
    assert loaded_spec.chroma == spec.chroma
    assert loaded_count == count
    edges_after_first = len(edges_repo.all())
    chroma_after_first = len(chroma_repo.all())

    persist_page(
        db_session,
        spec,
        count,
        run.imposition.press_sheet,
        run.operations,
    )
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
