"""Order must not depend on pricing; both packages load without a cycle."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

__all__ = [
    "test_order_package_does_not_import_pricing",
    "test_order_and_pricing_import_in_either_order",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]
_ORDER_PKG = _REPO_ROOT / "backend" / "new_core" / "order"


def test_order_package_does_not_import_pricing() -> None:
    """No order module may import backend.new_core.pricing."""
    offenders: list[str] = []
    for path in sorted(_ORDER_PKG.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        if "backend.new_core.pricing" in source:
            offenders.append(str(path.relative_to(_REPO_ROOT)))
    assert not offenders, "order imports pricing: " + ", ".join(offenders)


def test_order_and_pricing_import_in_either_order() -> None:
    """Fresh interpreter loads order.service and pricing in both orders."""
    pairs = (
        ("backend.new_core.order.service", "backend.new_core.pricing"),
        ("backend.new_core.pricing", "backend.new_core.order.service"),
    )
    for first, second in pairs:
        completed = subprocess.run(
            [sys.executable, "-c", f"import {first}; import {second}"],
            cwd=_REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert completed.returncode == 0, (
            f"import {first} then {second} failed:\n{completed.stderr}"
        )