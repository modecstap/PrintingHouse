"""Coating value object validation."""

import re

import pytest

from backend.new_core.coating import Coating
from backend.new_core.errors import InvalidInput


def _rejects(message: str, call: object) -> None:
    with pytest.raises(InvalidInput, match=f"^{re.escape(message)}$"):
        call()


@pytest.mark.parametrize("raw", ["", "   "])
def test_coating_rejects_blank(raw: str) -> None:
    _rejects(
        "Coating: покрытие не задано",
        lambda: Coating(raw),
    )


def test_coating_strips_surrounding_whitespace() -> None:
    coating = Coating("  Матовая  ")
    assert coating.name == "Матовая"