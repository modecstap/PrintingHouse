"""The blocks and the additional work that make one product."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from backend.new_core.errors import InvalidInput
from backend.new_core.product.additional_work import AdditionalWork
from backend.new_core.product.binding import Binding
from backend.new_core.product.page_specification import PageSpecification
from backend.new_core.imposition import Spread
from backend.new_core.values import Percent


__all__ = ["Product"]

@dataclass(frozen=True, slots=True)
class Product:
    """Value Object. The pages, optional binding, and additional work priced
    together as one product.
    """

    parts_markup: Percent
    binding_markup: Percent
    pages: Mapping[PageSpecification, int]
    operations: tuple[AdditionalWork, ...]
    binding: Binding | None = None

    def press_spread(self, specification: PageSpecification) -> Spread:
        """Returns the imposition cell for one block.

        Without binding this is the page as one sheet; with binding the
        binding decides (for staple, a two-sheet spread).

        :param specification: the block page specification.

        :return: spread passed to imposition for this block.
        """
        if self.binding is None:
            return Spread.from_format(specification.target, 1)
        return self.binding.press_spread(specification.target)

    def printed_pieces(self, specification: PageSpecification) -> int:
        """Returns how many block sheets one product needs for a block.

        Rounds the stored sheet count up to a multiple of the spread's
        sheet count. With one sheet per cell the stored count is unchanged.

        :param specification: the block page specification.

        :return: block sheets to print for one product copy of this block.

        :raises KeyError: if the block is not in ``pages``.
        """
        sheet_count = self.pages[specification]
        step = self.press_spread(specification).sheet_count
        return ((sheet_count + step - 1) // step) * step

    def binding_length_mm(self) -> int:
        """Returns the longest binding edge among blocks for this product.

        Uses the binding side on each block page format. Call only when
        ``binding`` is set.

        :return: maximum binding edge length in millimeters.

        :raises AttributeError: when ``binding`` is ``None``.
        """
        binding = self.binding
        assert binding is not None
        return max(
            binding.side.length_mm(specification.target)
            for specification in self.pages
        )

    def __post_init__(self) -> None:
        """Rejects a product with no pages or a negative page count.

        :raises InvalidInput: if pages is empty, a specification repeats,
            or a count is below zero.
        """
        raw = self.pages
        if isinstance(raw, Mapping):
            pages = dict(raw)
        else:
            pages: dict[PageSpecification, int] = {}
            for specification, count in raw:
                if specification in pages:
                    raise InvalidInput(
                        subject="Product",
                        reason="спецификация страницы повторяется",
                    )
                pages[specification] = count
        if not pages:
            raise InvalidInput(
                subject="Product",
                reason="нет страниц",
            )
        for count in pages.values():
            if count < 0:
                raise InvalidInput(
                    subject="Product",
                    reason=f"количество меньше 0, количество={count}",
                )
        object.__setattr__(self, "pages", MappingProxyType(pages))
