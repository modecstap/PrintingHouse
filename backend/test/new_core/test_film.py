"""Roll and packet film catalog entities and cost formulas."""

from decimal import Decimal

import pytest

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.materials.film import (
    FilmFactory,
    FilmID,
    LaminateKind,
    PacketFilm,
    RollFilm,
)
from backend.new_core.materials.film import FilmDensity
from backend.test.new_core.in_memory_repositories import InMemoryFilmRepository
from backend.new_core.values.money import Money


__all__ = [
    "test_film_id_rejects_negative",
    "test_roll_film_kind",
    "test_packet_film_kind",
    "test_roll_film_material_cost_uses_long_side_and_overhang",
    "test_roll_film_work_cost_scales_with_sides_and_times",
    "test_roll_film_covers_any_target",
    "test_packet_film_material_cost_ignores_press_and_sides",
    "test_packet_film_work_cost_ignores_sides",
    "test_packet_film_covers_target_via_format",
]


def _film_id() -> FilmID:
    return FilmID(1)


def _coating() -> Coating:
    return Coating("Матовая")


def test_film_id_rejects_negative() -> None:
    """Negative catalog ids are rejected."""
    with pytest.raises(InvalidInput, match=r"^film id: id меньше 0"):
        FilmID(-1)


def test_roll_film_kind() -> None:
    """Roll films expose the ROLL kind."""
    assert RollFilm.kind is LaminateKind.ROLL


def test_packet_film_kind() -> None:
    """Packet films expose the PACKET kind."""
    assert PacketFilm.kind is LaminateKind.PACKET


def test_roll_film_material_cost_uses_long_side_and_overhang() -> None:
    """330 mm long side (300+30) at price 3, two sides, three times."""
    film = RollFilm(
        _film_id(),
        "рулон",
        Money(Decimal(3)),
        FilmDensity(80),
        _coating(),
    )
    press = Format("press", height=200, width=300)
    assert film.material_cost(press_format=press, sides=2, times=3) == Money(
        Decimal("5.94"),
    )


def test_roll_film_work_cost_scales_with_sides_and_times() -> None:
    """Operator salary 4, two sides, three times."""
    film = RollFilm(
        _film_id(),
        "рулон",
        Money(Decimal(1)),
        FilmDensity(80),
        _coating(),
    )
    salary = Money(Decimal(4))
    assert film.work_cost(salary, sides=2, times=3) == Money(Decimal(24))


def test_roll_film_covers_any_target() -> None:
    """Roll film has no packet size limit."""
    film = RollFilm(
        _film_id(),
        "рулон",
        Money(Decimal(1)),
        FilmDensity(80),
        _coating(),
    )
    assert film.covers_target(Format("huge", height=2000, width=1500)) is True


def test_packet_film_material_cost_ignores_press_and_sides() -> None:
    """Material is price times passes only."""
    film = PacketFilm(
        _film_id(),
        "пакет",
        Money(Decimal(10)),
        FilmDensity(80),
        _coating(),
        format=Format("pack", height=320, width=450),
    )
    press = Format("press", height=700, width=1000)
    assert film.material_cost(press_format=press, sides=2, times=3) == Money(
        Decimal(30),
    )


def test_packet_film_work_cost_ignores_sides() -> None:
    """Packet work is salary times passes, not sides."""
    film = PacketFilm(
        _film_id(),
        "пакет",
        Money(Decimal(10)),
        FilmDensity(80),
        _coating(),
        format=Format("pack", height=320, width=450),
    )
    assert film.work_cost(Money(Decimal(4)), sides=2, times=3) == Money(
        Decimal(12),
    )


def test_packet_film_covers_target_via_format() -> None:
    """covers_target delegates to packet format."""
    film = PacketFilm(
        _film_id(),
        "пакет",
        Money(Decimal(10)),
        FilmDensity(80),
        _coating(),
        format=Format("pack", height=320, width=450),
    )
    assert film.covers_target(Format("A4", height=297, width=210)) is True
    assert film.covers_target(Format("large", height=500, width=400)) is False


def test_film_new_rejects_blank_name() -> None:
    """new rejects empty name via stripped_required_name."""
    factory = FilmFactory(InMemoryFilmRepository())
    with pytest.raises(InvalidInput, match="название не задано"):
        factory.new(
            "   ",
            Money(Decimal("1")),
            FilmDensity(50),
            _coating(),
            LaminateKind.ROLL,
        )


def test_roll_film_replace_rejects_kind_change() -> None:
    """Roll replace rejects switching to packet kind."""
    film = RollFilm(
        _film_id(),
        "рулон",
        Money(Decimal("1")),
        FilmDensity(80),
        _coating(),
    )
    with pytest.raises(InvalidInput, match="нельзя сменить тип"):
        film.replace(
            "рулон",
            Money(Decimal("1")),
            FilmDensity(80),
            _coating(),
            LaminateKind.PACKET,
            Format("A4", 297, 210),
        )


def test_film_rehydrate_packet_without_format_is_corrupt() -> None:
    """Packet row without format loads as corrupt, not an exception."""
    film = FilmFactory.rehydrate(
        _film_id(),
        "пакет",
        Money(Decimal("1")),
        FilmDensity(80),
        _coating(),
        LaminateKind.PACKET,
        None,
    )
    assert isinstance(film, PacketFilm)
    assert film.is_corrupt


def test_film_rehydrate_does_not_allocate_id() -> None:
    """rehydrate never calls repository next_id."""
    next_id_calls = 0

    class SpyRepo(InMemoryFilmRepository):
        def next_id(self) -> FilmID:
            nonlocal next_id_calls
            next_id_calls += 1
            return super().next_id()

    factory = FilmFactory(SpyRepo())
    film = factory.rehydrate(
        FilmID(5),
        "рулон",
        Money(Decimal("1")),
        FilmDensity(50),
        _coating(),
        LaminateKind.ROLL,
    )
    assert film.id == FilmID(5)
    assert next_id_calls == 0