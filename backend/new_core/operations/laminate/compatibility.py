"""Rejects film, laminator, mode, and product size combinations that cannot run."""

from __future__ import annotations

from backend.new_core.equipment.laminator.laminator import Laminator
from backend.new_core.errors import InvalidInput
from backend.new_core.format.format import Format
from backend.new_core.materials.film.film import Film, PacketFilm
from backend.new_core.product import Lamination

__all__ = ["reject_incompatible_lamination"]


def reject_incompatible_lamination(
    film: Film,
    laminator: Laminator,
    lamination: Lamination,
    target: Format,
) -> None:
    """Raises when lamination cannot run with this film, equipment, and product size.

    :param film: catalog film from the laminate operation.
    :param laminator: catalog laminator from the laminate operation.
    :param lamination: block lamination mode from the page specification.
    :param target: product page size from the page specification.
    """
    reasons: list[str] = []
    if film.kind is not laminator.kind:
        reasons.append(
            "тип плёнки не совпадает с типом ламинатора, "
            f"плёнка={film.kind.value}, ламинатор={laminator.kind.value}",
        )
    if isinstance(film, PacketFilm) and lamination is not Lamination.ONE_ONE:
        reasons.append("пакетная плёнка допустима только при ламинации 1+1")
    if isinstance(film, PacketFilm) and not film.covers_target(target):
        film_format = film.format
        reasons.append(
            "формат пакетной плёнки меньше изделия, "
            f"плёнка={film_format.width}×{film_format.height} мм, "
            f"изделие={target.width}×{target.height} мм",
        )
    if reasons:
        raise InvalidInput(subject="print_run", reason=reasons)