"""Named extra work on a product, with its price and markup."""

from dataclasses import dataclass

from backend.new_core.name import stripped_required_name
from backend.new_core.values import Money, Percent


__all__ = ["AdditionalWork"]

@dataclass(frozen=True, slots=True)
class AdditionalWork:
    """Value Object. One extra job on a product: its name, price,
    description, and markup.
    """

    name: str
    price: Money
    description: str
    markup: Percent

    def __post_init__(self) -> None:
        """Validates fields after construction.

        :raises InvalidInput: when the name is empty or whitespace-only.
        """
        object.__setattr__(
            self,
            "name",
            stripped_required_name(self.name, "AdditionalWork"),
        )
