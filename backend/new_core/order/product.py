"""The blocks and the additional work that make one product."""

from dataclasses import dataclass

from backend.new_core import PageSpecification
from backend.new_core.errors import InvalidInput
from backend.new_core.order.additional_work import AdditionalWork
from backend.new_core.values.percent import Percent


__all__ = ["Product"]

@dataclass(frozen=True, slots=True)
class Product:
    """Value Object. The pages and the additional work priced together
    as one product.
    """

    parts_markup: Percent
    pages: dict[PageSpecification, int]
    operations: tuple[AdditionalWork, ...]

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
