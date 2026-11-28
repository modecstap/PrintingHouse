"""Spread geometry from a page format via SpreadFactory.

Pure domain math in-process; no cache, background work, or storage.
No new routes; the factory does not take orders or prices.
"""

import pytest

from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.order.spread import Spread, SpreadFactory


__all__ = [
    "test_by_long_and_by_short_from_portrait_148_by_210",
    "test_by_long_and_by_short_from_square_100",
    "test_by_long_and_by_short_when_width_is_the_long_side",
    "test_spread_keeps_page_format_with_one_sheet",
    "test_spread_rejects_sheet_count_below_one",
]


def test_by_long_and_by_short_from_portrait_148_by_210():
    """Portrait 210 by 148: long spread 296 by 210, short 148 by 420."""
    page = Format(name="a5", height=210, width=148)

    by_long = SpreadFactory.by_long(page)
    assert by_long.width == 296
    assert by_long.height == 210
    assert by_long.name == "a5"
    assert by_long.sheet_count == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.width == 148
    assert by_short.height == 420
    assert by_short.name == "a5"
    assert by_short.sheet_count == 2


def test_by_long_and_by_short_from_square_100():
    """Square 100: long spread doubles width; short doubles height."""
    page = Format(name="square", height=100, width=100)

    by_long = SpreadFactory.by_long(page)
    assert by_long.width == 200
    assert by_long.height == 100
    assert by_long.name == "square"
    assert by_long.sheet_count == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.width == 100
    assert by_short.height == 200
    assert by_short.name == "square"
    assert by_short.sheet_count == 2


def test_by_long_and_by_short_when_width_is_the_long_side():
    """Landscape 148 by 210: long spread 210 by 296, short 420 by 148."""
    page = Format(name="landscape", height=148, width=210)

    by_long = SpreadFactory.by_long(page)
    assert by_long.width == 210
    assert by_long.height == 296
    assert by_long.name == "landscape"
    assert by_long.sheet_count == 2

    by_short = SpreadFactory.by_short(page)
    assert by_short.width == 420
    assert by_short.height == 148
    assert by_short.name == "landscape"
    assert by_short.sheet_count == 2


def test_spread_keeps_page_format_with_one_sheet():
    """A one-sheet cell keeps the page format without doubling a side."""
    page = Format(name="a5", height=210, width=148)
    spread = Spread.from_format(page, 1)

    assert spread.width == 148
    assert spread.height == 210
    assert spread.name == "a5"
    assert spread.sheet_count == 1


def test_spread_rejects_sheet_count_below_one():
    """Sheet count 0 and -1 are rejected with the same wording."""
    page = Format(name="a5", height=210, width=148)

    with pytest.raises(InvalidInput) as zero:
        Spread.from_format(page, 0)
    assert str(zero.value) == "Spread: число листов меньше 1, листы=0"

    with pytest.raises(InvalidInput) as negative:
        Spread.from_format(page, -1)
    assert str(negative.value) == "Spread: число листов меньше 1, листы=-1"
