"""Spread geometry from a page format via SpreadFactory.

Pure domain math in-process; no cache, background work, or storage.
No new routes; the factory does not take orders or prices.
"""

from backend.new_core.format import Format
from backend.new_core.order.spread import SpreadFactory


__all__ = [
    "test_by_long_and_by_short_from_portrait_148_by_210",
    "test_by_long_and_by_short_from_square_100",
    "test_by_long_and_by_short_when_width_is_the_long_side",
]


def test_by_long_and_by_short_from_portrait_148_by_210():
    """Portrait 210 by 148: long spread 296 by 210, short 148 by 420."""
    page = Format(name="a5", height=210, width=148)

    by_long = SpreadFactory.by_long(page)
    assert by_long.format.width == 296
    assert by_long.format.height == 210
    assert by_long.format.name == "a5"
    assert by_long.sheet_count() == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.format.width == 148
    assert by_short.format.height == 420
    assert by_short.format.name == "a5"
    assert by_short.sheet_count() == 2


def test_by_long_and_by_short_from_square_100():
    """Square 100: long spread doubles width; short doubles height."""
    page = Format(name="square", height=100, width=100)

    by_long = SpreadFactory.by_long(page)
    assert by_long.format.width == 200
    assert by_long.format.height == 100
    assert by_long.format.name == "square"
    assert by_long.sheet_count() == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.format.width == 100
    assert by_short.format.height == 200
    assert by_short.format.name == "square"
    assert by_short.sheet_count() == 2


def test_by_long_and_by_short_when_width_is_the_long_side():
    """Landscape 148 by 210: long spread 210 by 296, short 420 by 148."""
    page = Format(name="landscape", height=148, width=210)

    by_long = SpreadFactory.by_long(page)
    assert by_long.format.width == 210
    assert by_long.format.height == 296
    assert by_long.format.name == "landscape"
    assert by_long.sheet_count() == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.format.width == 420
    assert by_short.format.height == 148
    assert by_short.format.name == "landscape"
    assert by_short.sheet_count() == 2
