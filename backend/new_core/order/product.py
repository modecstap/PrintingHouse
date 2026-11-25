"""The blocks and the additional work that make one product."""

from dataclasses import dataclass

from backend.new_core import PageSpecification
from backend.new_core.errors import InvalidInput
from backend.new_core.format import Format
from backend.new_core.order.additional_work import AdditionalWork
from backend.new_core.order.binding import Binding
from backend.new_core.values.percent import Percent


__all__ = ["Product"]

@dataclass(frozen=True, slots=True)
class Product:
    """Value Object. The pages, optional binding, and additional work priced
    together as one product.
    """

    parts_markup: Percent
    pages: dict[PageSpecification, int]
    operations: tuple[AdditionalWork, ...]
    binding: Binding | None = None

    def press_format(self, specification: PageSpecification) -> Format:
        """Returns the imposition target for one block.

        Without binding this is the page format; with binding the binding
        decides (for staple, the spread format).

        :param specification: the block page specification.

        :return: format passed to imposition for this block.
        """
        if self.binding is None:
            return specification.target
        return self.binding.press_format(specification.target)

    def printed_pieces(self, specification: PageSpecification) -> int:
        """Returns how many press pieces one product needs for a block.

        Without binding this is the stored sheet count; with binding the
        binding converts sheets to pieces (staple spreads).

        :param specification: the block page specification.

        :return: pieces to print for one product copy of this block.

        :raises KeyError: if the block is not in ``pages``.
        """
        sheet_count = self.pages[specification]
        if self.binding is None:
            return sheet_count
        return self.binding.printed_pieces(sheet_count)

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

        :raises InvalidInput: if pages is empty or a count is below zero.
        """
        object.__setattr__(self, "pages", dict(self.pages))
        if not self.pages:
            raise InvalidInput(
                subject="Product",
                reason="нет страниц",
            )
        for count in self.pages.values():
            if count < 0:
                raise InvalidInput(
                    subject="Product",
                    reason=f"количество меньше 0, количество={count}",
                )
