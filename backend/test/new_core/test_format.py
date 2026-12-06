"""Format value object geometry."""

from backend.new_core.format import Format


__all__ = [
    "test_format_accommodates_axis_aligned",
    "test_format_accommodates_rotated",
    "test_format_accommodates_equal_sizes",
    "test_format_accommodates_rejects_too_small",
]


def test_format_accommodates_axis_aligned() -> None:
    """Larger outer format covers smaller inner without rotation."""
    outer = Format("sheet", height=400, width=300)
    inner = Format("card", height=200, width=100)
    assert outer.accommodates(inner) is True


def test_format_accommodates_rotated() -> None:
    """Inner fits only when the outer is considered rotated."""
    outer = Format("narrow", height=120, width=200)
    inner = Format("tall", height=180, width=110)
    assert outer.accommodates(inner) is True


def test_format_accommodates_equal_sizes() -> None:
    """Equal width and height is allowed."""
    size = Format("A4", height=297, width=210)
    assert size.accommodates(Format("copy", height=297, width=210)) is True


def test_format_accommodates_rejects_too_small() -> None:
    """Inner larger than outer in both orientations does not fit."""
    outer = Format("small", height=100, width=200)
    inner = Format("large", height=250, width=150)
    assert outer.accommodates(inner) is False